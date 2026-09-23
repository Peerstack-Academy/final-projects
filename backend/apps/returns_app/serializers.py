from rest_framework import serializers

from apps.inventory.models import MovieCopy
from apps.rentals.models import Rental

from .models import ReturnRecord


class ReturnRecordSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source="movie_copy.movie.title", read_only=True)
    copy_barcode = serializers.CharField(source="movie_copy.barcode", read_only=True, default=None)
    processed_by_email = serializers.EmailField(source="processed_by.email", read_only=True, default=None)

    class Meta:
        model = ReturnRecord
        fields = [
            "id", "rental", "movie_copy", "movie_title", "copy_barcode",
            "returned_at", "condition", "late_days", "late_fee",
            "processed_by", "processed_by_email", "notes", "created_at",
        ]
        read_only_fields = fields


class CreateReturnRecordRequestSerializer(serializers.Serializer):
    """POST /api/returns/ body — staff/admin confirms one copy's return."""

    rental = serializers.PrimaryKeyRelatedField(
        queryset=Rental.objects.filter(status__in=[Rental.Status.RENTED, Rental.Status.OVERDUE])
    )
    movie_copy = serializers.PrimaryKeyRelatedField(queryset=MovieCopy.objects.all())
    condition = serializers.ChoiceField(choices=ReturnRecord.Condition.choices)
    notes = serializers.CharField(required=False, allow_blank=True, default="")
