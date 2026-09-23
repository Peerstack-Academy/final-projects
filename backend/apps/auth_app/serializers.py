from datetime import date

from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.customers.models import CustomerProfile
from apps.users.models import User


class RegisterRequestSerializer(serializers.Serializer):
    """
    Public self-registration DTO. Always creates a CUSTOMER — staff and
    admin accounts are created by admins only (spec section 4/6), never
    through this endpoint.

    Creates the User *and* a minimal CustomerProfile together, in one
    transaction. A bare User with no profile can't actually use most of
    the API (wishlist, reservations, rentals, reviews all require
    request.user.customer_profile) — so self-registration needs to
    produce a fully usable account, the same way admin-created customers
    do via /api/customers/ (Phase 5).
    """

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    date_of_birth = serializers.DateField()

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
        user = User.objects.create_user(
            email=validated_data["email"], password=validated_data["password"], role=User.Role.CUSTOMER
        )
        CustomerProfile.objects.create(
            user=user,
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
            date_of_birth=validated_data["date_of_birth"],
        )
        return user


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Extends simplejwt's default pair serializer to authenticate by email
    (our USERNAME_FIELD) and embed the user's role as a token claim, so the
    frontend and downstream permission checks don't need an extra request.
    """

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["email"] = user.email
        return token
