"""
PaymentService — the only place that decides a payment succeeded/failed
and moves a Rental from PENDING_PAYMENT to RENTED (spec section 13).
Providers are looked up through PROVIDER_REGISTRY, never imported/called
directly by views, so adding a third provider never touches this flow.
"""
from django.db import transaction
from django.utils import timezone

from apps.rentals.models import Rental
from apps.rentals.services import RentalService
from apps.shared.exceptions import DomainError

from .models import Payment
from .providers import PayPalPaymentProvider, StripePaymentProvider


class RentalNotPayableError(DomainError):
    status_code = 409
    code = "RENTAL_NOT_PAYABLE"
    default_message = "Payment can only be processed for rentals in PENDING_PAYMENT status."


class PaymentAlreadyExistsError(DomainError):
    status_code = 409
    code = "PAYMENT_ALREADY_EXISTS"
    default_message = "A payment has already been recorded for this rental."


class RefundNotAllowedError(DomainError):
    status_code = 409
    code = "REFUND_NOT_ALLOWED"
    default_message = "Only a succeeded payment can be refunded."


class PaymentService:
    PROVIDER_REGISTRY = {
        Payment.Provider.STRIPE: StripePaymentProvider,
        Payment.Provider.PAYPAL: PayPalPaymentProvider,
    }

    @classmethod
    def get_provider(cls, provider_name):
        provider_cls = cls.PROVIDER_REGISTRY.get(provider_name)
        if provider_cls is None:
            raise DomainError(f"Unknown payment provider '{provider_name}'.", code="UNKNOWN_PROVIDER")
        return provider_cls()

    @classmethod
    @transaction.atomic
    def initiate_payment(cls, rental_id, provider_name, payment_method_token):
        rental = Rental.objects.select_for_update().get(id=rental_id)
        if rental.status != Rental.Status.PENDING_PAYMENT:
            raise RentalNotPayableError()
        if Payment.objects.filter(rental=rental, status=Payment.Status.SUCCEEDED).exists():
            raise PaymentAlreadyExistsError()

        provider = cls.get_provider(provider_name)
        result = provider.charge(
            amount=rental.total_amount, currency="USD", payment_method_token=payment_method_token
        )

        payment, _ = Payment.objects.update_or_create(
            rental=rental,
            defaults={
                "provider": provider_name,
                "amount": rental.total_amount,
                "currency": "USD",
                "provider_reference": result.reference or "",
                "status": Payment.Status.SUCCEEDED if result.success else Payment.Status.FAILED,
                "failure_reason": result.failure_reason or "",
                "paid_at": timezone.now() if result.success else None,
            },
        )

        if result.success:
            RentalService.mark_rented(rental.id)

        return payment

    @classmethod
    @transaction.atomic
    def refund_payment(cls, payment_id):
        payment = Payment.objects.select_for_update().select_related("rental").get(id=payment_id)
        if payment.status != Payment.Status.SUCCEEDED:
            raise RefundNotAllowedError()

        provider = cls.get_provider(payment.provider)
        result = provider.refund(payment.provider_reference, payment.amount)
        if not result.success:
            raise DomainError(result.failure_reason or "Refund failed.", code="REFUND_FAILED")

        payment.status = Payment.Status.REFUNDED
        payment.refund_reference = result.reference or ""
        payment.refunded_at = timezone.now()
        payment.save(update_fields=["status", "refund_reference", "refunded_at", "updated_at"])

        rental = payment.rental
        rental.status = Rental.Status.REFUNDED
        rental.save(update_fields=["status", "updated_at"])
        return payment

    @classmethod
    @transaction.atomic
    def handle_provider_webhook_success(cls, provider_reference):
        """Called by webhook handlers once a provider confirms a charge succeeded server-side."""
        payment = (
            Payment.objects.select_for_update()
            .select_related("rental")
            .filter(provider_reference=provider_reference)
            .first()
        )
        if payment is None or payment.status == Payment.Status.SUCCEEDED:
            return payment
        payment.status = Payment.Status.SUCCEEDED
        payment.paid_at = timezone.now()
        payment.save(update_fields=["status", "paid_at", "updated_at"])
        if payment.rental.status == Rental.Status.PENDING_PAYMENT:
            RentalService.mark_rented(payment.rental_id)
        return payment

    @classmethod
    @transaction.atomic
    def handle_provider_webhook_failure(cls, provider_reference, reason):
        payment = Payment.objects.select_for_update().filter(provider_reference=provider_reference).first()
        if payment is None:
            return None
        payment.status = Payment.Status.FAILED
        payment.failure_reason = reason or ""
        payment.save(update_fields=["status", "failure_reason", "updated_at"])
        return payment
