from typing import Optional

from rest_framework import serializers

from apps.users.models import User


class UserResponseSerializer(serializers.ModelSerializer):
    """
    Safe, read-only representation of a user. Never includes the password
    hash. Includes the linked profile id (customer or staff) so a
    frontend can go straight to GET /api/customers/{id}/ or
    /api/staff/{id}/ — both of which allow owner access — instead of
    needing the admin-only list endpoint to "find my own profile".
    """

    customer_profile_id = serializers.SerializerMethodField()
    staff_profile_id = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "role", "is_active", "created_at", "customer_profile_id", "staff_profile_id"]
        read_only_fields = fields

    def get_customer_profile_id(self, obj) -> Optional[str]:
        profile = getattr(obj, "customer_profile", None)
        return str(profile.id) if profile else None

    def get_staff_profile_id(self, obj) -> Optional[str]:
        profile = getattr(obj, "staff_profile", None)
        return str(profile.id) if profile else None
