"""Payment API routes"""

from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, status

from app.domain.payments.schemas import (
    PaymentIntentCreate,
    PaymentIntentResponse,
)
from app.domain.payments.service import PaymentService

router = APIRouter()


def get_payment_service() -> PaymentService:
    """Dependency to get payment service"""
    return PaymentService()


@router.post("/intents", response_model=PaymentIntentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment_intent(
    intent_data: PaymentIntentCreate,
    service: PaymentService = Depends(get_payment_service),
    # TODO: Get user_id from JWT
) -> PaymentIntentResponse:
    """Create a payment intent"""
    user_id = UUID("00000000-0000-0000-0000-000000000000")  # Placeholder
    
    payment, client_secret = await service.create_payment_intent(user_id, intent_data)
    
    return PaymentIntentResponse(
        payment_id=payment.id,
        client_secret=client_secret,
        amount=payment.amount,
        currency=payment.currency,
        status=payment.status,
    )


@router.post("/webhooks/stripe", status_code=status.HTTP_200_OK)
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None, alias="Stripe-Signature"),
    service: PaymentService = Depends(get_payment_service),
) -> dict[str, str]:
    """Handle Stripe webhook"""
    payload = await request.body()
    
    await service.handle_webhook("stripe", payload, stripe_signature)
    
    return {"status": "success"}


@router.post("/webhooks/paystack", status_code=status.HTTP_200_OK)
async def paystack_webhook(
    request: Request,
    service: PaymentService = Depends(get_payment_service),
) -> dict[str, str]:
    """Handle Paystack webhook"""
    payload = await request.body()
    signature = request.headers.get("x-paystack-signature", "")
    
    await service.handle_webhook("paystack", payload, signature)
    
    return {"status": "success"}

