"""Booking API routes"""

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.domain.bookings.schemas import (
    BookingCancel,
    BookingConfirm,
    BookingCreate,
    BookingHold,
    BookingHoldResponse,
    BookingResponse,
    LeaseResponse,
    LeaseSign,
)
from app.domain.bookings.service import BookingService

router = APIRouter()


def get_booking_service(session: AsyncSession = Depends(get_db)) -> BookingService:
    """Dependency to get booking service"""
    return BookingService(session)


@router.post("/hold", response_model=BookingHoldResponse, status_code=status.HTTP_201_CREATED)
async def hold_property(
    hold_data: BookingHold,
    service: BookingService = Depends(get_booking_service),
    # TODO: Get student_id from JWT
) -> BookingHoldResponse:
    """Hold a property for a limited time"""
    student_id = UUID("00000000-0000-0000-0000-000000000000")  # Placeholder
    
    booking, hold_key, held_until = await service.hold_property(student_id, hold_data)
    
    expires_in = int((held_until - booking.created_at).total_seconds())
    
    return BookingHoldResponse(
        booking_id=booking.id,
        hold_key=hold_key,
        held_until=held_until,
        expires_in_seconds=expires_in,
    )


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(
    booking_data: BookingCreate,
    service: BookingService = Depends(get_booking_service),
    # TODO: Get student_id from JWT
) -> BookingResponse:
    """Create a new booking"""
    student_id = UUID("00000000-0000-0000-0000-000000000000")  # Placeholder
    
    booking = await service.create_booking(student_id, booking_data)
    return BookingResponse.model_validate(booking)


@router.post("/{booking_id}/confirm", response_model=BookingResponse)
async def confirm_booking(
    booking_id: UUID,
    confirm_data: BookingConfirm,
    service: BookingService = Depends(get_booking_service),
    # TODO: Get student_id from JWT
) -> BookingResponse:
    """Confirm booking after deposit payment"""
    student_id = None  # TODO: Get from JWT
    
    booking = await service.confirm_booking(booking_id, confirm_data.payment_id, student_id)
    return BookingResponse.model_validate(booking)


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
async def cancel_booking(
    booking_id: UUID,
    cancel_data: BookingCancel,
    service: BookingService = Depends(get_booking_service),
    # TODO: Get user_id from JWT
) -> BookingResponse:
    """Cancel a booking"""
    user_id = UUID("00000000-0000-0000-0000-000000000000")  # Placeholder
    
    booking = await service.cancel_booking(booking_id, cancel_data.reason, user_id)
    return BookingResponse.model_validate(booking)


@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(
    booking_id: UUID,
    service: BookingService = Depends(get_booking_service),
) -> BookingResponse:
    """Get booking by ID"""
    booking = await service.get_booking(booking_id)
    return BookingResponse.model_validate(booking)


# Lease endpoints
@router.get("/leases/{lease_id}", response_model=LeaseResponse)
async def get_lease(
    lease_id: UUID,
    service: BookingService = Depends(get_booking_service),
) -> LeaseResponse:
    """Get lease by ID"""
    lease = await service.get_lease(lease_id)
    return LeaseResponse.model_validate(lease)


@router.post("/leases/{lease_id}/sign", response_model=LeaseResponse)
async def sign_lease(
    lease_id: UUID,
    sign_data: LeaseSign,
    service: BookingService = Depends(get_booking_service),
    # TODO: Get user_id from JWT and determine if tenant or landlord
) -> LeaseResponse:
    """Sign a lease"""
    user_id = UUID("00000000-0000-0000-0000-000000000000")  # Placeholder
    is_tenant = True  # TODO: Determine from lease
    
    lease = await service.sign_lease(lease_id, user_id, is_tenant)
    return LeaseResponse.model_validate(lease)

