from rest_framework import serializers

from apps.catalog.models import Movie

from .models import MovieReview, Wishlist


class MovieReviewSerializer(serializers.ModelSerializer):
    customer_number = serializers.CharField(source="customer.customer_number", read_only=True)
    movie_title = serializers.CharField(source="movie.title", read_only=True)

    class Meta:
        model = MovieReview
        fields = [
            "id", "customer", "customer_number", "movie", "movie_title",
            "rating", "comment", "is_flagged", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "customer", "customer_number", "movie_title", "is_flagged", "created_at", "updated_at"]


class SubmitMovieReviewRequestSerializer(serializers.Serializer):
    movie = serializers.PrimaryKeyRelatedField(queryset=Movie.objects.filter(is_archived=False))
    rating = serializers.IntegerField(min_value=1, max_value=10)
    comment = serializers.CharField(required=False, allow_blank=True, default="")


class UpdateMovieReviewRequestSerializer(serializers.Serializer):
    rating = serializers.IntegerField(min_value=1, max_value=10, required=False)
    comment = serializers.CharField(required=False, allow_blank=True)


class ModerateReviewRequestSerializer(serializers.Serializer):
    is_flagged = serializers.BooleanField()


class WishlistSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source="movie.title", read_only=True)
    movie_poster = serializers.ImageField(source="movie.poster", read_only=True, default=None)

    class Meta:
        model = Wishlist
        fields = ["id", "movie", "movie_title", "movie_poster", "created_at"]
        read_only_fields = ["id", "movie_title", "movie_poster", "created_at"]

    def validate_movie(self, value):
        if value.is_archived:
            raise serializers.ValidationError("This movie is no longer available.")
        return value
