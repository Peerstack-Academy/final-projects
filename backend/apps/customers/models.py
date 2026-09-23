import uuid

from django.core.validators import RegexValidator
from django.db import models

from apps.shared.models import BaseModel


def generate_customer_number():
    return f"CUS-{uuid.uuid4().hex[:8].upper()}"


class CustomerProfile(BaseModel):
    """
    Identity/profile data for a CUSTOMER user (spec section 6.1). The
    linked User row handles authentication only; real identity fields
    live here.
    """

    user = models.OneToOneField("users.User", on_delete=models.CASCADE, related_name="customer_profile")

    customer_number = models.CharField(max_length=20, unique=True, default=generate_customer_number, editable=False)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    phone_number = models.CharField(
        max_length=30, blank=True, default="",
        validators=[RegexValidator(r"^\+?[0-9\s\-()]{7,30}$", "Enter a valid phone number.")],
    )
    billing_address = models.CharField(max_length=255, blank=True, default="")
    pickup_branch = models.ForeignKey(
        "inventory.Branch", on_delete=models.SET_NULL, null=True, blank=True, related_name="pickup_customers"
    )
    emergency_contact_name = models.CharField(max_length=150, blank=True, default="")
    emergency_contact_phone = models.CharField(max_length=30, blank=True, default="")

    class Meta:
        app_label = "customers"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.customer_number})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
