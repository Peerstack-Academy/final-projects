import uuid
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.shared.models import BaseModel


class Rental(BaseModel):
    """
    Confirmed borrowing transaction (spec section 5/10). Recorded per
    checkout session — `checkout_reference` identifies that session so a
    single "cart" of movies becomes one Rental with many RentalItems,
    never one Rental per item.
    """

    class Status(models.TextChoices):
        PENDING_PAYMENT = "PENDING_PAYMENT", "Pending payment"
        RENTED = "RENTED", "Rented"
        RETURNED = "RETURNED", "Returned"
        OVERDUE = "OVERDUE", "Overdue"
        CANCELLED = "CANCELLED", "Cancelled"
        REFUNDED = "REFUNDED", "Refunded"

    checkout_reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    customer = models.ForeignKey("customers.CustomerProfile", on_delete=models.PROTECT, related_name="rentals")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING_PAYMENT)

    # Centrally-calculated totals (spec section 10/11) — never recomputed
    # ad hoc in views; always via RentalPricingService.
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    late_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))

    rental_duration_days = models.PositiveSmallIntegerField(default=7)
    rented_at = models.DateTimeField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "rentals"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["customer", "status"]),
            models.Index(fields=["due_date"]),
        ]

    def __str__(self):
        return f"Rental({self.checkout_reference}) — {self.status}"


class RentalItem(BaseModel):
    """Explicit link between a Rental and one specific MovieCopy (spec section 5)."""

    rental = models.ForeignKey(Rental, on_delete=models.CASCADE, related_name="items")
    movie_copy = models.ForeignKey("inventory.MovieCopy", on_delete=models.PROTECT, related_name="rental_items")

    # Snapshot of pricing at the moment of checkout — prices can change
    # later without altering the amount the customer already agreed to.
    unit_price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0"))])
    deposit = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0"))

    class Meta:
        app_label = "rentals"
        ordering = ["-created_at"]
        constraints = [
            # A given copy can only be an active (non-archived) line item
            # once — it can't be checked out twice in parallel rentals.
            models.UniqueConstraint(
                fields=["movie_copy"],
                condition=models.Q(is_archived=False),
                name="one_active_rental_item_per_copy",
            )
        ]

    def __str__(self):
        return f"RentalItem(rental={self.rental_id}, copy={self.movie_copy_id})"
