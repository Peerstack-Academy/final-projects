from rest_framework import serializers

from apps.catalog.models import Movie, MovieFormat
from apps.reservations.models import Reservation

from .models import Rental, RentalItem


class RentalItemSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source="movie_copy.movie.title", read_only=True)
    copy_barcode = serializers.CharField(source="movie_copy.barcode", read_only=True, default=None)

    class Meta:
        model = RentalItem
        fields = ["id", "movie_copy", "movie_title", "copy_barcode", "unit_price", "deposit"]
        read_only_fields = fields


class RentalSerializer(serializers.ModelSerializer):
    items = RentalItemSerializer(many=True, read_only=True)
    customer_number = serializers.CharField(source="customer.customer_number", read_only=True)

    class Meta:
        model = Rental
        fields = [
            "id", "checkout_reference", "customer", "customer_number", "status", "items",
            "subtotal", "discount_amount", "deposit_amount", "late_fee_amount", "tax_amount", "total_amount",
            "rental_duration_days", "rented_at", "due_date", "returned_at", "created_at",
        ]
        read_only_fields = fields


class CheckoutItemSerializer(serializers.Serializer):
    """One line in a checkout request — either a reservation to fulfil, or a fresh movie/format to pick a copy for."""

    reservation = serializers.PrimaryKeyRelatedField(
        queryset=Reservation.objects.filter(status=Reservation.Status.ACTIVE), required=False
    )
    movie = serializers.PrimaryKeyRelatedField(queryset=Movie.objects.filter(is_archived=False), required=False)
    format = serializers.PrimaryKeyRelatedField(
        queryset=MovieFormat.objects.filter(is_archived=False), required=False, allow_null=True
    )

    def validate(self, attrs):
        if not attrs.get("reservation") and not attrs.get("movie"):
            raise serializers.ValidationError("Each item needs either a 'reservation' or a 'movie'.")
        return attrs


class CreateRentalRequestSerializer(serializers.Serializer):
    """POST /api/rentals/ body — a checkout session covering one or more items."""

    items = CheckoutItemSerializer(many=True)
    discount_code = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("At least one item is required.")
        return value
