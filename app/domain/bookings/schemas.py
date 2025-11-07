"""Booking and Lease schemas"""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.domain.bookings.models import BookingStatus, LeaseStatus


class BookingCreate(BaseModel):
    """Schema for creating a booking"""
    property_id: UUID
    move_in_date: datetime
    duration_months: int = Field(..., ge=1, le=24)
    notes: str | None = None
    
    @field_validator("move_in_date")
    @classmethod
    def validate_move_in_date(cls, v: datetime) -> datetime:
        """Validate move-in date is in the future"""
        if v < datetime.utcnow():
            raise ValueError("Move-in date must be in the future")
        return v


class BookingHold(BaseModel):
    """Schema for holding a property"""
    property_id: UUID
    move_in_date: datetime
    duration_months: int = Field(..., ge=1, le=24)


class BookingHoldResponse(BaseModel):
    """Response after holding a property"""
    booking_id: UUID
    hold_key: str
    held_until: datetime
    expires_in_seconds: int


class BookingConfirm(BaseModel):
    """Schema for confirming a booking"""
    payment_id: UUID


class BookingResponse(BaseModel):
    """Schema for booking response"""
    id: UUID
    property_id: UUID
    student_id: UUID
    landlord_id: UUID
    status: BookingStatus
    move_in_date: datetime
    move_out_date: datetime | None
    duration_months: int
    monthly_rent: Decimal
    security_deposit: Decimal
    total_amount: Decimal
    currency: str
    deposit_paid: bool
    deposit_paid_at: datetime | None
    held_until: datetime | None
    notes: str | None
    created_at: datetime
    updated_at: datetime
    confirmed_at: datetime | None
    
    model_config = {"from_attributes": True}


class BookingCancel(BaseModel):
    """Schema for cancelling a booking"""
    reason: str = Field(..., min_length=10, max_length=500)


class LeaseCreate(BaseModel):
    """Schema for creating a lease (internal use)"""
    booking_id: UUID
    terms: str | None = None
    special_conditions: str | None = None


class LeaseResponse(BaseModel):
    """Schema for lease response"""
    id: UUID
    booking_id: UUID
    property_id: UUID
    tenant_id: UUID
    landlord_id: UUID
    status: LeaseStatus
    lease_number: str
    start_date: datetime
    end_date: datetime
    monthly_rent: Decimal
    security_deposit: Decimal
    currency: str
    document_url: str | None
    signed_by_tenant: bool
    signed_by_landlord: bool
    tenant_signed_at: datetime | None
    landlord_signed_at: datetime | None
    terms: str | None
    special_conditions: str | None
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class LeaseSign(BaseModel):
    """Schema for signing a lease"""
    signature_data: str  # Could be base64 encoded signature image or digital signature


class LeaseTerminate(BaseModel):
    """Schema for terminating a lease"""
    reason: str = Field(..., min_length=10, max_length=500)

