from django.db import models

from apps.shared.models import BaseModel


class Reservation(BaseModel):
    """
    Temporary hold on a movie copy before checkout/pickup (spec section 12).
    PostgreSQL is the source of truth for status; Redis (see services.py)
    only caches the active hold for fast lookups — never the other way
    around (spec section 22).
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        EXPIRED = "EXPIRED", "Expired"
        CANCELLED = "CANCELLED", "Cancelled"
        FULFILLED = "FULFILLED", "Fulfilled"

    customer = models.ForeignKey("customers.CustomerProfile", on_delete=models.CASCADE, related_name="reservations")
    movie = models.ForeignKey("catalog.Movie", on_delete=models.CASCADE, related_name="reservations")
    movie_copy = models.ForeignKey("inventory.MovieCopy", on_delete=models.CASCADE, related_name="reservations")

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    reserved_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        app_label = "reservations"
        ordering = ["-reserved_at"]
        indexes = [
            models.Index(fields=["status", "expires_at"]),
            models.Index(fields=["customer", "status"]),
        ]

    def __str__(self):
        return f"Reservation({self.customer_id} -> {self.movie_copy_id}, {self.status})"
