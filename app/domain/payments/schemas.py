"""Payment schemas"""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.payments.models import PaymentStatus, PaymentType


class PaymentIntentCreate(BaseModel):
    """Schema for creating a payment intent"""
    amount: Decimal = Field(..., ge=0)
    currency: str = "NGN"
    payment_type: PaymentType
    description: str | None = None
    
    # References
    booking_id: UUID | None = None
    ticket_id: UUID | None = None
    order_id: UUID | None = None


class PaymentIntentResponse(BaseModel):
    """Response after creating payment intent"""
    payment_id: UUID
    client_secret: str
    amount: Decimal
    currency: str
    status: PaymentStatus


class PaymentConfirm(BaseModel):
    """Schema for confirming a payment"""
    payment_method_id: str | None = None


class PaymentResponse(BaseModel):
    """Schema for payment response"""
    id: UUID
    user_id: UUID
    payment_type: PaymentType
    status: PaymentStatus
    amount: Decimal
    currency: str
    provider: str
    description: str | None
    created_at: datetime
    processed_at: datetime | None
    
    model_config = {"from_attributes": True}


class WebhookEvent(BaseModel):
    """Schema for payment provider webhook events"""
    provider: str
    event_type: str
    event_id: str
    data: dict

