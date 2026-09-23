from rest_framework import serializers

from .models import AgeRating, Genre, Movie, MovieCastMember, MovieFormat


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ["id", "name", "description", "is_active", "is_archived", "created_at", "updated_at"]
        read_only_fields = ["id", "is_active", "is_archived", "created_at", "updated_at"]


class MovieFormatSerializer(serializers.ModelSerializer):
    class Meta:
        model = MovieFormat
        fields = ["id", "name", "description", "is_active", "is_archived", "created_at", "updated_at"]
        read_only_fields = ["id", "is_active", "is_archived", "created_at", "updated_at"]


class AgeRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgeRating
        fields = [
            "id",
            "name",
            "description",
            "minimum_age",
            "sort_order",
            "is_active",
            "is_archived",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_active", "is_archived", "created_at", "updated_at"]


class MovieListSerializer(serializers.ModelSerializer):
    """Compact representation for catalog browsing/search results grids."""

    genre = serializers.CharField(source="genre.name", read_only=True)
    age_rating = serializers.CharField(source="age_rating.name", read_only=True)
    available_copy_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Movie
        fields = [
            "id",
            "title",
            "release_year",
            "rating",
            "duration_minutes",
            "poster",
            "status",
            "genre",
            "age_rating",
            "available_copy_count",
        ]


class MovieCastMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = MovieCastMember
        fields = ["id", "actor_name", "character_name", "photo_url", "billing_order"]
        read_only_fields = fields


class MovieDetailSerializer(serializers.ModelSerializer):
    """Full representation for a movie's detail page."""

    genre = GenreSerializer(read_only=True)
    age_rating = AgeRatingSerializer(read_only=True)
    cast_members = MovieCastMemberSerializer(many=True, read_only=True)

    class Meta:
        model = Movie
        fields = [
            "id",
            "title",
            "description",
            "release_year",
            "rating",
            "duration_minutes",
            "poster",
            "trailer_url",
            "status",
            "genre",
            "age_rating",
            "cast_members",
            "is_active",
            "is_archived",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "rating", "is_active", "is_archived", "created_at", "updated_at"]


class CreateMovieRequestSerializer(serializers.ModelSerializer):
    """
    Write DTO used for both create and update. `genre_id`/`age_rating_id`
    are validated against existing, non-archived rows so a movie can never
    be attached to a genre that has been archived out of use.
    """

    genre_id = serializers.PrimaryKeyRelatedField(
        source="genre", queryset=Genre.objects.filter(is_archived=False)
    )
    age_rating_id = serializers.PrimaryKeyRelatedField(
        source="age_rating", queryset=AgeRating.objects.filter(is_archived=False)
    )

    class Meta:
        model = Movie
        fields = [
            "title",
            "description",
            "release_year",
            "duration_minutes",
            "poster",
            "trailer_url",
            "status",
            "genre_id",
            "age_rating_id",
        ]

    def validate_release_year(self, value):
        from datetime import date

        if value > date.today().year + 1:
            raise serializers.ValidationError("Release year cannot be too far in the future.")
        return value
