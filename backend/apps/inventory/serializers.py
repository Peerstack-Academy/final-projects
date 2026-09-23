from rest_framework import serializers

from apps.catalog.models import Movie, MovieFormat

from .models import Branch, MovieCopy, RentalPrice


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = [
            "id", "name", "code", "address_line", "city", "country",
            "phone_number", "email", "is_active", "is_archived", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "is_active", "is_archived", "created_at", "updated_at"]


class MovieCopySerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source="movie.title", read_only=True)
    format_name = serializers.CharField(source="format.name", read_only=True)
    branch_name = serializers.CharField(source="branch.name", read_only=True, default=None)

    class Meta:
        model = MovieCopy
        fields = [
            "id", "movie", "movie_title", "format", "format_name", "branch", "branch_name",
            "copy_type", "copy_role", "status", "barcode",
            "is_active", "is_archived", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "status", "is_active", "is_archived", "created_at", "updated_at"]

    def validate(self, attrs):
        copy_type = attrs.get("copy_type", getattr(self.instance, "copy_type", None))
        branch = attrs.get("branch", getattr(self.instance, "branch", None))
        if copy_type == MovieCopy.CopyType.PHYSICAL_COPY and branch is None:
            raise serializers.ValidationError("A physical copy must be assigned to a branch.")
        if copy_type == MovieCopy.CopyType.DIGITAL_LICENSE and branch is not None:
            raise serializers.ValidationError("A digital license must not be assigned to a physical branch.")
        return attrs


class MovieCopyStatusUpdateSerializer(serializers.Serializer):
    """
    Narrow DTO for explicit status transitions (e.g. marking a copy
    DAMAGED/LOST/ARCHIVED from the admin panel). Rental/return flows
    (Phases 7 & 9) manage RENTED/RETURNED transitions themselves via
    services, not through this endpoint.
    """

    status = serializers.ChoiceField(
        choices=[
            MovieCopy.Status.AVAILABLE,
            MovieCopy.Status.DAMAGED,
            MovieCopy.Status.LOST,
            MovieCopy.Status.ARCHIVED,
        ]
    )


class RentalPriceSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source="movie.title", read_only=True)
    format_name = serializers.CharField(source="format.name", read_only=True)

    class Meta:
        model = RentalPrice
        fields = [
            "id", "movie", "movie_title", "format", "format_name",
            "rental_price", "deposit_amount", "daily_late_fee", "rental_duration_days",
            "is_current", "is_active", "is_archived", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "is_active", "is_archived", "created_at", "updated_at"]

    def validate(self, attrs):
        movie = attrs.get("movie", getattr(self.instance, "movie", None))
        fmt = attrs.get("format", getattr(self.instance, "format", None))
        is_current = attrs.get("is_current", getattr(self.instance, "is_current", True))

        if is_current and movie and fmt:
            clashing = RentalPrice.objects.filter(
                movie=movie, format=fmt, is_current=True, is_archived=False
            )
            if self.instance:
                clashing = clashing.exclude(pk=self.instance.pk)
            if clashing.exists():
                raise serializers.ValidationError(
                    "This movie/format already has an active price. Archive it before adding a new one."
                )
        return attrs
