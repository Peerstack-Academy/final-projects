from decimal import Decimal

from django.db import models

from apps.shared.models import BaseModel


class Payment(BaseModel):
    """
    One payment attempt/record per Rental (spec section 13). Only ever
    stores a provider-issued reference token — never raw card numbers,
    CVV, or full payment credentials (spec section 10/20/27).
    """

    class Provider(models.TextChoices):
        STRIPE = "STRIPE", "Stripe"
        PAYPAL = "PAYPAL", "PayPal"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        SUCCEEDED = "SUCCEEDED", "Succeeded"
        FAILED = "FAILED", "Failed"
        REFUNDED = "REFUNDED", "Refunded"

    rental = models.OneToOneField("rentals.Rental", on_delete=models.PROTECT, related_name="payment")
    provider = models.CharField(max_length=20, choices=Provider.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    currency = models.CharField(max_length=3, default="USD")

    # Provider-issued reference only (Stripe PaymentIntent id, PayPal capture
    # id, etc.) — safe to store; never a card number or payment credential.
    provider_reference = models.CharField(max_length=255, blank=True, default="")
    refund_reference = models.CharField(max_length=255, blank=True, default="")
    failure_reason = models.CharField(max_length=500, blank=True, default="")

    paid_at = models.DateTimeField(null=True, blank=True)
    refunded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "payments"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status"]), models.Index(fields=["provider_reference"])]

    def __str__(self):
        return f"Payment(rental={self.rental_id}, {self.provider}, {self.status})"
