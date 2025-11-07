"""Booking service layer"""

import secrets
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.cache import get_cache_client
from app.domain.bookings.models import Booking, BookingStatus, Lease, LeaseStatus
from app.domain.bookings.repo import BookingRepository
from app.domain.bookings.schemas import BookingCreate, BookingHold
from app.settings import get_settings

settings = get_settings()


class BookingService:
    """Business logic for booking operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = BookingRepository(session)
    
    async def hold_property(
        self,
        student_id: UUID,
        hold_data: BookingHold,
    ) -> tuple[Booking, str, datetime]:
        """
        Hold a property for a limited time using Redis TTL
        Returns: (booking, hold_key, expires_at)
        """
        # TODO: Verify property exists and is available
        # TODO: Get property details (price, landlord_id)
        
        # For now, use placeholder values
        landlord_id = UUID("00000000-0000-0000-0000-000000000000")
        monthly_rent = Decimal("500000.00")
        security_deposit = monthly_rent * Decimal(str(settings.BOOKING_DEPOSIT_PERCENTAGE / 100))
        
        # Calculate hold expiration
        hold_minutes = settings.BOOKING_HOLD_TTL_MINUTES
        held_until = datetime.utcnow() + timedelta(minutes=hold_minutes)
        
        # Generate hold key
        hold_key = secrets.token_urlsafe(32)
        
        # Create booking with pending status
        booking = Booking(
            property_id=hold_data.property_id,
            student_id=student_id,
            landlord_id=landlord_id,
            status=BookingStatus.PENDING,
            move_in_date=hold_data.move_in_date,
            duration_months=hold_data.duration_months,
            monthly_rent=monthly_rent,
            security_deposit=security_deposit,
            total_amount=monthly_rent * hold_data.duration_months + security_deposit,
            held_until=held_until,
            hold_key=hold_key,
        )
        
        booking = await self.repo.create(booking)
        
        # Store hold in Redis with TTL
        cache = await get_cache_client()
        hold_redis_key = f"hold:property:{hold_data.property_id}"
        await cache.set(hold_redis_key, str(booking.id), ttl=hold_minutes * 60)
        
        # TODO: Publish PropertyHeld event
        
        return booking, hold_key, held_until
    
    async def create_booking(
        self,
        student_id: UUID,
        booking_data: BookingCreate,
    ) -> Booking:
        """Create a booking (bypassing hold for direct booking)"""
        # TODO: Verify property exists and is available
        # TODO: Get property details
        
        landlord_id = UUID("00000000-0000-0000-0000-000000000000")
        monthly_rent = Decimal("500000.00")
        security_deposit = monthly_rent * Decimal(str(settings.BOOKING_DEPOSIT_PERCENTAGE / 100))
        
        booking = Booking(
            property_id=booking_data.property_id,
            student_id=student_id,
            landlord_id=landlord_id,
            status=BookingStatus.PENDING,
            move_in_date=booking_data.move_in_date,
            duration_months=booking_data.duration_months,
            monthly_rent=monthly_rent,
            security_deposit=security_deposit,
            total_amount=monthly_rent * booking_data.duration_months + security_deposit,
            notes=booking_data.notes,
        )
        
        booking = await self.repo.create(booking)
        
        # TODO: Publish BookingCreated event
        
        return booking
    
    async def confirm_booking(
        self,
        booking_id: UUID,
        payment_id: UUID,
        student_id: UUID | None = None,
    ) -> Booking:
        """Confirm booking after deposit payment"""
        booking = await self.repo.get_by_id(booking_id)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found",
            )
        
        # Verify ownership
        if student_id and booking.student_id != student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized",
            )
        
        # Verify booking is still pending
        if booking.status != BookingStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Booking is {booking.status.value}, cannot confirm",
            )
        
        # Check if hold has expired
        if booking.held_until and booking.held_until < datetime.utcnow():
            booking.status = BookingStatus.EXPIRED
            await self.repo.update(booking)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking hold has expired",
            )
        
        # Update booking
        booking.status = BookingStatus.CONFIRMED
        booking.deposit_paid = True
        booking.deposit_paid_at = datetime.utcnow()
        booking.deposit_payment_id = payment_id
        booking.confirmed_at = datetime.utcnow()
        
        booking = await self.repo.update(booking)
        
        # Release hold from Redis
        if booking.hold_key:
            cache = await get_cache_client()
            await cache.delete(f"hold:property:{booking.property_id}")
        
        # Create lease
        await self._create_lease_from_booking(booking)
        
        # TODO: Publish BookingConfirmed event
        
        return booking
    
    async def cancel_booking(
        self,
        booking_id: UUID,
        reason: str,
        user_id: UUID,
    ) -> Booking:
        """Cancel a booking"""
        booking = await self.repo.get_by_id(booking_id)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found",
            )
        
        # Verify user is student or landlord
        if booking.student_id != user_id and booking.landlord_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized",
            )
        
        # Can only cancel pending or confirmed bookings
        if booking.status not in [BookingStatus.PENDING, BookingStatus.CONFIRMED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot cancel booking with status {booking.status.value}",
            )
        
        booking.status = BookingStatus.CANCELLED
        booking.cancellation_reason = reason
        booking.cancelled_at = datetime.utcnow()
        
        booking = await self.repo.update(booking)
        
        # Release hold
        if booking.hold_key:
            cache = await get_cache_client()
            await cache.delete(f"hold:property:{booking.property_id}")
        
        # TODO: Publish BookingCancelled event
        # TODO: Process refund if applicable
        
        return booking
    
    async def get_booking(self, booking_id: UUID) -> Booking:
        """Get booking by ID"""
        booking = await self.repo.get_by_id(booking_id)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found",
            )
        return booking
    
    async def _create_lease_from_booking(self, booking: Booking) -> Lease:
        """Create lease from confirmed booking"""
        # Generate lease number
        lease_number = f"LEASE-{datetime.utcnow().strftime('%Y%m')}-{booking.id.hex[:8].upper()}"
        
        # Calculate dates
        start_date = booking.move_in_date
        end_date = start_date + timedelta(days=booking.duration_months * 30)
        
        lease = Lease(
            booking_id=booking.id,
            property_id=booking.property_id,
            tenant_id=booking.student_id,
            landlord_id=booking.landlord_id,
            status=LeaseStatus.ACTIVE,
            lease_number=lease_number,
            start_date=start_date,
            end_date=end_date,
            monthly_rent=booking.monthly_rent,
            security_deposit=booking.security_deposit,
            currency=booking.currency,
        )
        
        lease = await self.repo.create_lease(lease)
        
        # TODO: Generate lease document
        # TODO: Publish LeaseCreated event
        
        return lease
    
    async def get_lease(self, lease_id: UUID) -> Lease:
        """Get lease by ID"""
        lease = await self.repo.get_lease_by_id(lease_id)
        if not lease:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lease not found",
            )
        return lease
    
    async def sign_lease(
        self,
        lease_id: UUID,
        user_id: UUID,
        is_tenant: bool,
    ) -> Lease:
        """Sign lease (tenant or landlord)"""
        lease = await self.get_lease(lease_id)
        
        # Verify user
        if is_tenant and lease.tenant_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized",
            )
        
        if not is_tenant and lease.landlord_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized",
            )
        
        # Sign
        now = datetime.utcnow()
        if is_tenant:
            lease.signed_by_tenant = True
            lease.tenant_signed_at = now
        else:
            lease.signed_by_landlord = True
            lease.landlord_signed_at = now
        
        lease = await self.repo.update_lease(lease)
        
        # TODO: Publish LeaseSigned event
        
        return lease

