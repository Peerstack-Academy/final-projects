from datetime import date

from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from apps.inventory.models import Branch
from apps.users.models import User

from .models import CustomerProfile


class CustomerProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    is_active = serializers.BooleanField(source="user.is_active", read_only=True)

    class Meta:
        model = CustomerProfile
        fields = [
            "id", "customer_number", "email", "first_name", "last_name", "date_of_birth",
            "phone_number", "billing_address", "pickup_branch", "emergency_contact_name",
            "emergency_contact_phone", "is_active", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "customer_number", "email", "is_active", "created_at", "updated_at"]

    def validate_date_of_birth(self, value):
        if value >= date.today():
            raise serializers.ValidationError("Date of birth must be in the past.")
        return value


class CreateCustomerRequestSerializer(serializers.Serializer):
    """
    Admin-only DTO for creating a full customer account (User + profile) in
    one call (spec section 4.1: "Allow admins to create staff and customer
    accounts with complete profile information"). Public self-registration
    (Phase 2's /api/auth/register/) only creates the bare User; admins use
    this endpoint when they need the full profile set up immediately.
    """

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    date_of_birth = serializers.DateField()
    phone_number = serializers.CharField(max_length=30, required=False, allow_blank=True)
    billing_address = serializers.CharField(max_length=255, required=False, allow_blank=True)
    pickup_branch = serializers.PrimaryKeyRelatedField(
        queryset=Branch.objects.filter(is_archived=False), required=False, allow_null=True
    )
    emergency_contact_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    emergency_contact_phone = serializers.CharField(max_length=30, required=False, allow_blank=True)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate_date_of_birth(self, value):
        if value >= date.today():
            raise serializers.ValidationError("Date of birth must be in the past.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        password = validated_data.pop("password")
        email = validated_data.pop("email")
        user = User.objects.create_user(email=email, password=password, role=User.Role.CUSTOMER)
        return CustomerProfile.objects.create(user=user, **validated_data)
