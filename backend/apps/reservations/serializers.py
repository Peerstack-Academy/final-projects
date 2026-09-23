from rest_framework import serializers

from apps.catalog.models import Movie, MovieFormat

from .models import Reservation


class ReservationSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source="movie.title", read_only=True)
    copy_barcode = serializers.CharField(source="movie_copy.barcode", read_only=True, default=None)
    branch_name = serializers.CharField(source="movie_copy.branch.name", read_only=True, default=None)
    customer_number = serializers.CharField(source="customer.customer_number", read_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id", "customer", "customer_number", "movie", "movie_title", "movie_copy",
            "copy_barcode", "branch_name", "status", "reserved_at", "expires_at", "created_at",
        ]
        read_only_fields = fields


class CreateReservationRequestSerializer(serializers.Serializer):
    """Customer picks a movie (and optionally a specific format); a copy is chosen and locked server-side."""

    movie = serializers.PrimaryKeyRelatedField(queryset=Movie.objects.filter(is_archived=False))
    format = serializers.PrimaryKeyRelatedField(
        queryset=MovieFormat.objects.filter(is_archived=False), required=False, allow_null=True
    )
