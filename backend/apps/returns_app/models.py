from decimal import Decimal

from django.db import models

from apps.shared.models import BaseModel


class ReturnRecord(BaseModel):
    """
    Confirmation record tracking a returned copy's condition and late-fee
    result (spec section 5/14). One row per (rental, movie_copy) — a
    multi-item rental produces one ReturnRecord per copy as each is
    physically handed back, so partial returns are representable.
    """

    class Condition(models.TextChoices):
        GOOD = "GOOD", "Good"
        DAMAGED = "DAMAGED", "Damaged"
        LOST = "LOST", "Lost"

    rental = models.ForeignKey("rentals.Rental", on_delete=models.PROTECT, related_name="return_records")
    movie_copy = models.ForeignKey("inventory.MovieCopy", on_delete=models.PROTECT, related_name="return_records")

    returned_at = models.DateTimeField(auto_now_add=True)
    condition = models.CharField(max_length=20, choices=Condition.choices)
    late_days = models.PositiveIntegerField(default=0)
    late_fee = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0"))

    processed_by = models.ForeignKey(
        "users.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="processed_returns",
        help_text="Staff/admin who processed this return.",
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        app_label = "returns"
        ordering = ["-returned_at"]
        constraints = [
            # A given copy can only be actively returned once per rental —
            # prevents double-processing the same physical hand-back.
            models.UniqueConstraint(
                fields=["rental", "movie_copy"],
                condition=models.Q(is_archived=False),
                name="one_active_return_per_rental_copy",
            )
        ]

    def __str__(self):
        return f"ReturnRecord(rental={self.rental_id}, copy={self.movie_copy_id}, {self.condition})"
