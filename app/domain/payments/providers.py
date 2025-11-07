"""Payment provider adapters"""

from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Any

from app.settings import get_settings

settings = get_settings()


class PaymentProvider(ABC):
    """Abstract base class for payment providers"""
    
    @abstractmethod
    async def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        metadata: dict[str, Any] | None = None,
    ) -> tuple[str, str]:
        """
        Create a payment intent
        Returns: (payment_intent_id, client_secret)
        """
        pass
    
    @abstractmethod
    async def confirm_payment(
        self,
        payment_intent_id: str,
        payment_method_id: str | None = None,
    ) -> bool:
        """Confirm a payment"""
        pass
    
    @abstractmethod
    async def get_payment_status(self, payment_intent_id: str) -> str:
        """Get payment status"""
        pass
    
    @abstractmethod
    async def refund_payment(
        self,
        payment_id: str,
        amount: Decimal | None = None,
    ) -> bool:
        """Refund a payment"""
        pass
    
    @abstractmethod
    async def verify_webhook(
        self,
        payload: bytes,
        signature: str,
    ) -> dict[str, Any]:
        """Verify webhook signature and return event data"""
        pass


class StripeProvider(PaymentProvider):
    """Stripe payment provider"""
    
    def __init__(self):
        self.api_key = settings.STRIPE_API_KEY
        self.webhook_secret = settings.STRIPE_WEBHOOK_SECRET
        # TODO: Initialize Stripe client
        # import stripe
        # stripe.api_key = self.api_key
    
    async def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        metadata: dict[str, Any] | None = None,
    ) -> tuple[str, str]:
        """Create Stripe payment intent"""
        # TODO: Implement Stripe payment intent creation
        # intent = stripe.PaymentIntent.create(
        #     amount=int(amount * 100),  # Convert to cents
        #     currency=currency.lower(),
        #     metadata=metadata or {},
        # )
        # return intent.id, intent.client_secret
        
        # Placeholder
        return "pi_placeholder", "secret_placeholder"
    
    async def confirm_payment(
        self,
        payment_intent_id: str,
        payment_method_id: str | None = None,
    ) -> bool:
        """Confirm Stripe payment"""
        # TODO: Implement Stripe payment confirmation
        # if payment_method_id:
        #     stripe.PaymentIntent.confirm(
        #         payment_intent_id,
        #         payment_method=payment_method_id,
        #     )
        return True
    
    async def get_payment_status(self, payment_intent_id: str) -> str:
        """Get Stripe payment status"""
        # TODO: Implement Stripe status check
        # intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        # return intent.status
        return "succeeded"
    
    async def refund_payment(
        self,
        payment_id: str,
        amount: Decimal | None = None,
    ) -> bool:
        """Refund Stripe payment"""
        # TODO: Implement Stripe refund
        # stripe.Refund.create(
        #     payment_intent=payment_id,
        #     amount=int(amount * 100) if amount else None,
        # )
        return True
    
    async def verify_webhook(
        self,
        payload: bytes,
        signature: str,
    ) -> dict[str, Any]:
        """Verify Stripe webhook"""
        # TODO: Implement Stripe webhook verification
        # import stripe
        # event = stripe.Webhook.construct_event(
        #     payload,
        #     signature,
        #     self.webhook_secret,
        # )
        # return event.to_dict()
        return {}


class PaystackProvider(PaymentProvider):
    """Paystack payment provider"""
    
    def __init__(self):
        self.secret_key = settings.PAYSTACK_SECRET_KEY
        # TODO: Initialize Paystack client
    
    async def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        metadata: dict[str, Any] | None = None,
    ) -> tuple[str, str]:
        """Create Paystack transaction"""
        # TODO: Implement Paystack transaction initialization
        return "txn_placeholder", "access_code_placeholder"
    
    async def confirm_payment(
        self,
        payment_intent_id: str,
        payment_method_id: str | None = None,
    ) -> bool:
        """Verify Paystack transaction"""
        # TODO: Implement Paystack transaction verification
        return True
    
    async def get_payment_status(self, payment_intent_id: str) -> str:
        """Get Paystack transaction status"""
        # TODO: Implement Paystack status check
        return "success"
    
    async def refund_payment(
        self,
        payment_id: str,
        amount: Decimal | None = None,
    ) -> bool:
        """Refund Paystack payment"""
        # TODO: Implement Paystack refund
        return True
    
    async def verify_webhook(
        self,
        payload: bytes,
        signature: str,
    ) -> dict[str, Any]:
        """Verify Paystack webhook"""
        # TODO: Implement Paystack webhook verification
        return {}


def get_payment_provider(provider_name: str = "stripe") -> PaymentProvider:
    """Factory function to get payment provider"""
    if provider_name == "paystack" and settings.FEATURE_PAYMENT_PAYSTACK:
        return PaystackProvider()
    else:
        return StripeProvider()

