from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.shared.models import BaseModel


class MembershipPlan(BaseModel):
    """
    A subscription tier admins can offer (spec section 13 "Future
    expansion opportunities" — membership plans / monthly rental
    subscriptions). A plan grants a percentage discount on every rental
    subtotal while a customer's membership is active.
    """

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")
    monthly_price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0"))])
    rental_discount_percent = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("0"),
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("100"))],
        help_text="Percentage off the rental subtotal for members, e.g. 10.00 = 10% off.",
    )
    max_active_rentals = models.PositiveSmallIntegerField(
        default=0, help_text="0 = no limit beyond normal copy availability.",
    )

    class Meta:
        app_label = "promotions"
        ordering = ["monthly_price"]

    def __str__(self):
        return f"{self.name} (${self.monthly_price}/mo, {self.rental_discount_percent}% off)"


class CustomerMembership(BaseModel):
    """
    Links a customer to a MembershipPlan for a period of time. Only one
    active membership per customer at a time (enforced below) — upgrading
    plans means ending the old membership and starting a new one, which
    keeps billing history honest instead of silently overwriting it.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"

    customer = models.ForeignKey(
        "customers.CustomerProfile", on_delete=models.CASCADE, related_name="memberships"
    )
    plan = models.ForeignKey(MembershipPlan, on_delete=models.PROTECT, related_name="subscriptions")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    started_at = models.DateTimeField(default=timezone.now)
    ends_at = models.DateTimeField(null=True, blank=True, help_text="Null while active and open-ended.")
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "promotions"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["customer"],
                condition=models.Q(status="ACTIVE", is_archived=False),
                name="one_active_membership_per_customer",
            )
        ]

    def __str__(self):
        return f"{self.customer_id} -> {self.plan.name} ({self.status})"


class DiscountCode(BaseModel):
    """
    A redeemable promo code (spec section 4.1 "Create and manage discount
    codes"). Applied at rental checkout via RentalService — see
    apps.promotions.services.DiscountService.
    """

    class DiscountType(models.TextChoices):
        PERCENTAGE = "PERCENTAGE", "Percentage off"
        FIXED_AMOUNT = "FIXED_AMOUNT", "Fixed amount off"

    code = models.CharField(max_length=32, unique=True)
    description = models.CharField(max_length=255, blank=True, default="")
    discount_type = models.CharField(max_length=20, choices=DiscountType.choices)
    discount_value = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0"))])

    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField(null=True, blank=True, help_text="Null = no expiry.")
    max_redemptions = models.PositiveIntegerField(default=0, help_text="0 = unlimited.")
    times_redeemed = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = "promotions"
        ordering = ["-created_at"]

    def __str__(self):
        return self.code

    def is_valid_now(self):
        now = timezone.now()
        if self.is_archived or not self.is_active:
            return False
        if now < self.valid_from:
            return False
        if self.valid_until and now > self.valid_until:
            return False
        if self.max_redemptions and self.times_redeemed >= self.max_redemptions:
            return False
        return True

    def calculate_discount(self, subtotal: Decimal) -> Decimal:
        if self.discount_type == self.DiscountType.PERCENTAGE:
            return (subtotal * self.discount_value / Decimal("100")).quantize(Decimal("0.01"))
        return min(self.discount_value, subtotal)
