from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.shared.models import BaseModel


class Branch(BaseModel):
    """
    A physical rental location. Digital-only inventory (DIGITAL_LICENSE
    copies) is not tied to a branch, so MovieCopy.branch is nullable.
    """

    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=20, unique=True, help_text="Short internal code, e.g. 'DTN-01'.")
    address_line = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=30, blank=True, default="")
    email = models.EmailField(blank=True, default="")

    class Meta:
        app_label = "inventory"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class MovieCopy(BaseModel):
    """
    A single rentable unit — a physical disc at a branch, or a digital
    license (spec section 9). This is what a customer actually rents; the
    Movie record itself is never directly rentable.
    """

    class CopyType(models.TextChoices):
        PHYSICAL_COPY = "PHYSICAL_COPY", "Physical copy"
        DIGITAL_LICENSE = "DIGITAL_LICENSE", "Digital license"

    class CopyRole(models.TextChoices):
        PRIMARY_COPY = "PRIMARY_COPY", "Primary copy"
        BRANCH_COPY = "BRANCH_COPY", "Branch copy"
        DIGITAL_LICENSE = "DIGITAL_LICENSE", "Digital license"

    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        RESERVED = "RESERVED", "Reserved"
        RENTED = "RENTED", "Rented"
        RETURNED = "RETURNED", "Returned"
        DAMAGED = "DAMAGED", "Damaged"
        LOST = "LOST", "Lost"
        ARCHIVED = "ARCHIVED", "Archived"

    # A copy can never be rented in these statuses (spec section 9).
    UNRENTABLE_STATUSES = {Status.RENTED, Status.DAMAGED, Status.LOST, Status.ARCHIVED, Status.RESERVED}

    movie = models.ForeignKey("catalog.Movie", on_delete=models.CASCADE, related_name="copies")
    format = models.ForeignKey("catalog.MovieFormat", on_delete=models.PROTECT, related_name="copies")
    branch = models.ForeignKey(
        Branch, on_delete=models.PROTECT, related_name="copies", null=True, blank=True,
        help_text="Null for DIGITAL_LICENSE copies not tied to a physical location.",
    )

    copy_type = models.CharField(max_length=20, choices=CopyType.choices)
    copy_role = models.CharField(max_length=20, choices=CopyRole.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    barcode = models.CharField(max_length=64, unique=True, null=True, blank=True)

    class Meta:
        app_label = "inventory"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["movie", "status"]),
        ]

    def __str__(self):
        return f"{self.movie.title} — {self.get_copy_type_display()} [{self.status}]"

    def is_rentable(self):
        return self.status not in self.UNRENTABLE_STATUSES and self.is_active and not self.is_archived


class RentalPrice(BaseModel):
    """
    Pricing for a movie format. Only one active price per (movie, format)
    at a time (spec section 8/11) — enforced by the partial unique
    constraint below plus RentalPricingService in the rentals app (Phase 7).
    """

    movie = models.ForeignKey("catalog.Movie", on_delete=models.CASCADE, related_name="prices")
    format = models.ForeignKey("catalog.MovieFormat", on_delete=models.PROTECT, related_name="prices")
    rental_price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0"))])
    deposit_amount = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("0"), validators=[MinValueValidator(Decimal("0"))]
    )
    daily_late_fee = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("0"), validators=[MinValueValidator(Decimal("0"))]
    )
    rental_duration_days = models.PositiveSmallIntegerField(default=7)
    is_current = models.BooleanField(
        default=True, help_text="Only one is_current=True row per (movie, format) is allowed."
    )

    class Meta:
        app_label = "inventory"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["movie", "format"],
                condition=models.Q(is_current=True, is_archived=False),
                name="one_current_price_per_movie_format",
            )
        ]

    def __str__(self):
        return f"{self.movie.title} / {self.format.name}: {self.rental_price}"
