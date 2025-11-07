"""Booking repository for database operations"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.bookings.models import Booking, BookingStatus, Lease, LeaseStatus


class BookingRepository:
    """Repository for Booking database operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, booking: Booking) -> Booking:
        """Create a new booking"""
        self.session.add(booking)
        await self.session.flush()
        await self.session.refresh(booking)
        return booking
    
    async def get_by_id(self, booking_id: UUID) -> Booking | None:
        """Get booking by ID"""
        result = await self.session.execute(
            select(Booking).where(Booking.id == booking_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_hold_key(self, hold_key: str) -> Booking | None:
        """Get booking by hold key"""
        result = await self.session.execute(
            select(Booking).where(Booking.hold_key == hold_key)
        )
        return result.scalar_one_or_none()
    
    async def get_student_bookings(
        self,
        student_id: UUID,
        status: BookingStatus | None = None,
    ) -> list[Booking]:
        """Get all bookings for a student"""
        query = select(Booking).where(Booking.student_id == student_id)
        
        if status:
            query = query.where(Booking.status == status)
        
        query = query.order_by(Booking.created_at.desc())
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_landlord_bookings(
        self,
        landlord_id: UUID,
        status: BookingStatus | None = None,
    ) -> list[Booking]:
        """Get all bookings for a landlord"""
        query = select(Booking).where(Booking.landlord_id == landlord_id)
        
        if status:
            query = query.where(Booking.status == status)
        
        query = query.order_by(Booking.created_at.desc())
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update(self, booking: Booking) -> Booking:
        """Update booking"""
        await self.session.flush()
        await self.session.refresh(booking)
        return booking
    
    # Lease operations
    async def create_lease(self, lease: Lease) -> Lease:
        """Create a new lease"""
        self.session.add(lease)
        await self.session.flush()
        await self.session.refresh(lease)
        return lease
    
    async def get_lease_by_id(self, lease_id: UUID) -> Lease | None:
        """Get lease by ID"""
        result = await self.session.execute(
            select(Lease).where(Lease.id == lease_id)
        )
        return result.scalar_one_or_none()
    
    async def get_lease_by_booking_id(self, booking_id: UUID) -> Lease | None:
        """Get lease by booking ID"""
        result = await self.session.execute(
            select(Lease).where(Lease.booking_id == booking_id)
        )
        return result.scalar_one_or_none()
    
    async def get_tenant_leases(
        self,
        tenant_id: UUID,
        status: LeaseStatus | None = None,
    ) -> list[Lease]:
        """Get all leases for a tenant"""
        query = select(Lease).where(Lease.tenant_id == tenant_id)
        
        if status:
            query = query.where(Lease.status == status)
        
        query = query.order_by(Lease.created_at.desc())
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update_lease(self, lease: Lease) -> Lease:
        """Update lease"""
        await self.session.flush()
        await self.session.refresh(lease)
        return lease

