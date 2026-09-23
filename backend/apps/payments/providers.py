"""
Payment provider abstraction (spec section 2/13): rental/business logic
never talks to Stripe or PayPal directly — only through this interface —
so switching or adding a provider never touches apps/rentals or apps/payments/services.py.
"""
import logging
from dataclasses import dataclass
from typing import Optional

from django.conf import settings

from apps.shared.exceptions import DomainError

logger = logging.getLogger("movie_rental")


class PaymentProviderNotConfiguredError(DomainError):
    status_code = 503
    code = "PAYMENT_PROVIDER_NOT_CONFIGURED"
    default_message = "This payment provider is not configured."


@dataclass
class ChargeResult:
    success: bool
    reference: Optional[str]
    failure_reason: Optional[str] = None


@dataclass
class RefundResult:
    success: bool
    reference: Optional[str]
    failure_reason: Optional[str] = None


class PaymentProvider:
    """Base interface every concrete provider implements."""

    name = "base"

    def charge(self, amount, currency, payment_method_token) -> ChargeResult:
        raise NotImplementedError

    def refund(self, provider_reference, amount) -> RefundResult:
        raise NotImplementedError


class StripePaymentProvider(PaymentProvider):
    """
    Real integration against the official `stripe` SDK. `payment_method_token`
    is expected to be a Stripe PaymentMethod id created client-side (Stripe's
    recommended flow — the frontend never sends raw card data to our
    backend at all, only to Stripe directly).
    """

    name = "stripe"

    def __init__(self):
        if not settings.STRIPE_SECRET_KEY:
            raise PaymentProviderNotConfiguredError("Stripe is not configured (STRIPE_SECRET_KEY is empty).")
        import stripe

        stripe.api_key = settings.STRIPE_SECRET_KEY
        self._stripe = stripe

    def charge(self, amount, currency, payment_method_token) -> ChargeResult:
        try:
            intent = self._stripe.PaymentIntent.create(
                amount=int(amount * 100),  # Stripe uses the smallest currency unit (cents).
                currency=currency.lower(),
                payment_method=payment_method_token,
                confirm=True,
                automatic_payment_methods={"enabled": True, "allow_redirects": "never"},
            )
            if intent.status == "succeeded":
                return ChargeResult(success=True, reference=intent.id)
            return ChargeResult(success=False, reference=intent.id, failure_reason=f"Stripe status: {intent.status}")
        except self._stripe.error.StripeError as exc:
            logger.warning("Stripe charge failed: %s", exc.code if hasattr(exc, "code") else exc)
            message = getattr(exc, "user_message", None) or str(exc)
            return ChargeResult(success=False, reference=None, failure_reason=message)

    def refund(self, provider_reference, amount) -> RefundResult:
        try:
            refund = self._stripe.Refund.create(payment_intent=provider_reference, amount=int(amount * 100))
            success = refund.status in ("succeeded", "pending")
            return RefundResult(success=success, reference=refund.id)
        except self._stripe.error.StripeError as exc:
            message = getattr(exc, "user_message", None) or str(exc)
            return RefundResult(success=False, reference=None, failure_reason=message)

    @staticmethod
    def verify_webhook(payload: bytes, signature_header: str):
        """
        Verifies a Stripe webhook signature and returns the parsed Event.
        Pure local HMAC-SHA256 verification against STRIPE_WEBHOOK_SECRET —
        no network call required (this is how Stripe's signing scheme
        works by design).
        """
        import stripe

        if not settings.STRIPE_WEBHOOK_SECRET:
            raise PaymentProviderNotConfiguredError("STRIPE_WEBHOOK_SECRET is not configured.")
        try:
            return stripe.Webhook.construct_event(payload, signature_header, settings.STRIPE_WEBHOOK_SECRET)
        except (ValueError, stripe.error.SignatureVerificationError) as exc:
            raise DomainError("Invalid Stripe webhook signature.", code="INVALID_WEBHOOK_SIGNATURE") from exc


class PayPalPaymentProvider(PaymentProvider):
    """
    Real integration against PayPal's REST Orders API (v2). `payment_method_token`
    is expected to be a PayPal Order id already approved by the payer
    client-side; this provider captures it server-side.
    """

    name = "paypal"

    def __init__(self):
        if not settings.PAYPAL_CLIENT_ID or not settings.PAYPAL_CLIENT_SECRET:
            raise PaymentProviderNotConfiguredError("PayPal is not configured (client id/secret empty).")
        self.client_id = settings.PAYPAL_CLIENT_ID
        self.client_secret = settings.PAYPAL_CLIENT_SECRET
        self.base_url = settings.PAYPAL_API_BASE

    def _access_token(self):
        import requests

        response = requests.post(
            f"{self.base_url}/v1/oauth2/token",
            auth=(self.client_id, self.client_secret),
            data={"grant_type": "client_credentials"},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()["access_token"]

    def charge(self, amount, currency, payment_method_token) -> ChargeResult:
        import requests

        try:
            token = self._access_token()
            response = requests.post(
                f"{self.base_url}/v2/checkout/orders/{payment_method_token}/capture",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                timeout=10,
            )
            data = response.json()
            if response.status_code in (200, 201) and data.get("status") == "COMPLETED":
                capture_id = data["purchase_units"][0]["payments"]["captures"][0]["id"]
                return ChargeResult(success=True, reference=capture_id)
            return ChargeResult(success=False, reference=None, failure_reason=data.get("message", "PayPal capture failed"))
        except requests.RequestException as exc:
            logger.warning("PayPal charge request failed: %s", exc)
            return ChargeResult(success=False, reference=None, failure_reason=str(exc))

    def refund(self, provider_reference, amount) -> RefundResult:
        import requests

        try:
            token = self._access_token()
            response = requests.post(
                f"{self.base_url}/v2/payments/captures/{provider_reference}/refund",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json={"amount": {"value": str(amount), "currency_code": "USD"}},
                timeout=10,
            )
            data = response.json()
            if response.status_code in (200, 201) and data.get("status") == "COMPLETED":
                return RefundResult(success=True, reference=data.get("id"))
            return RefundResult(success=False, reference=None, failure_reason=data.get("message", "PayPal refund failed"))
        except requests.RequestException as exc:
            return RefundResult(success=False, reference=None, failure_reason=str(exc))
