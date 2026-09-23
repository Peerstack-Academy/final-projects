import uuid

from django.db import models


class BaseModel(models.Model):
    """
    Common fields for every domain entity in the system.

    - UUID primary key (non-guessable, safe to expose in URLs)
    - created_at / updated_at audit timestamps
    - is_active / is_archived / deleted_at instead of hard deletes,
      so rental history is never destroyed (see spec section 7 / 11).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_archived = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]

    def archive(self):
        self.is_archived = True
        self.is_active = False
        self.save(update_fields=["is_archived", "is_active", "updated_at"])
