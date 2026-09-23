import uuid

from django.core.validators import RegexValidator
from django.db import models

from apps.shared.models import BaseModel


def generate_staff_number():
    return f"STF-{uuid.uuid4().hex[:8].upper()}"


class StaffProfile(BaseModel):
    """
    Identity/profile + branch scoping for a STAFF user (spec section 6.1
    and section 5's "Staff can only access operations allowed by their
    branch/permission scope"). The FK to Branch is what
    IsBranchScopedStaff (apps.shared.permissions) checks against.
    """

    user = models.OneToOneField("users.User", on_delete=models.CASCADE, related_name="staff_profile")

    staff_number = models.CharField(max_length=20, unique=True, default=generate_staff_number, editable=False)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    phone_number = models.CharField(
        max_length=30, blank=True, default="",
        validators=[RegexValidator(r"^\+?[0-9\s\-()]{7,30}$", "Enter a valid phone number.")],
    )
    branch = models.ForeignKey("inventory.Branch", on_delete=models.PROTECT, related_name="staff_members")
    hired_at = models.DateField(null=True, blank=True)

    class Meta:
        app_label = "staff"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.staff_number}) — {self.branch.code}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
