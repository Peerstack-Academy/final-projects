from django.db.models import Count, Q
from django_filters import rest_framework as django_filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.shared.exceptions import DomainError
from apps.shared.permissions import IsAdminOrReadOnly
from apps.shared.views import ArchivableModelViewSet

from .models import AgeRating, Genre, Movie, MovieFormat
from .services import RecommendationService
from .serializers import (
    AgeRatingSerializer,
    CreateMovieRequestSerializer,
    GenreSerializer,
    MovieDetailSerializer,
    MovieFormatSerializer,
    MovieListSerializer,
)


class GenreViewSet(ArchivableModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]
    filterset_fields = ["is_archived"]


class MovieFormatViewSet(ArchivableModelViewSet):
    queryset = MovieFormat.objects.all()
    serializer_class = MovieFormatSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]
    filterset_fields = ["is_archived"]


class AgeRatingViewSet(ArchivableModelViewSet):
    queryset = AgeRating.objects.all()
    serializer_class = AgeRatingSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]
    ordering_fields = ["sort_order", "name", "created_at"]
    filterset_fields = ["is_archived"]


class MovieFilterSet(django_filters.FilterSet):
    """
    Supports spec section 21's query params: ?genre=, ?release_year=,
    ?rating=, ?available=true, ?format=.
    """

    genre = django_filters.CharFilter(field_name="genre__name", lookup_expr="iexact")
    release_year = django_filters.NumberFilter(field_name="release_year")
    rating = django_filters.NumberFilter(field_name="rating", lookup_expr="gte")
    available = django_filters.BooleanFilter(method="filter_available")
    format = django_filters.CharFilter(field_name="copies__format__name", lookup_expr="iexact")

    class Meta:
        model = Movie
        fields = ["genre", "release_year", "rating", "available", "format"]

    def filter_available(self, queryset, name, value):
        from apps.inventory.models import MovieCopy

        if value:
            return queryset.filter(copies__status=MovieCopy.Status.AVAILABLE).distinct()
        return queryset.exclude(copies__status=MovieCopy.Status.AVAILABLE).distinct()


class MovieViewSet(ArchivableModelViewSet):
    """
    Public catalog browsing (list/retrieve, spec section 4.3) and
    admin-only management (create/update/archive, spec section 4.1).
    """

    permission_classes = [IsAdminOrReadOnly]
    filterset_class = MovieFilterSet
    search_fields = ["title", "description"]
    ordering_fields = ["title", "release_year", "rating", "created_at"]

    def get_queryset(self):
        from apps.inventory.models import MovieCopy

        queryset = Movie.objects.select_related("genre", "age_rating").prefetch_related("cast_members")
        if self.action == "list":
            queryset = queryset.annotate(
                available_copy_count=Count(
                    "copies", filter=Q(copies__status=MovieCopy.Status.AVAILABLE)
                )
            ).order_by("-created_at")
        # Public visitors only see published, non-archived movies.
        # Admins see everything, including drafts/archived, for management.
        user = self.request.user
        if not (user and user.is_authenticated and user.role == "ADMIN"):
            queryset = queryset.filter(status=Movie.Status.PUBLISHED, is_archived=False)
        return queryset

    def get_serializer_class(self):
        if self.action == "list":
            return MovieListSerializer
        if self.action in ("create", "update", "partial_update"):
            return CreateMovieRequestSerializer
        return MovieDetailSerializer

    def get_serializer(self, *args, **kwargs):
        # create/update use CreateMovieRequestSerializer for validation, but
        # the response body should always be the full detail representation
        # (entities are never returned raw — spec section 19).
        serializer = super().get_serializer(*args, **kwargs)
        return serializer

    def create(self, request, *args, **kwargs):
        from rest_framework.response import Response
        from rest_framework import status

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        movie = serializer.save()
        return Response(MovieDetailSerializer(movie, context=self.get_serializer_context()).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        from rest_framework.response import Response

        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        movie = serializer.save()
        return Response(MovieDetailSerializer(movie, context=self.get_serializer_context()).data)

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def recommended(self, request):
        """GET /api/movies/recommended/ — personalized picks for the authenticated customer."""
        customer_profile = getattr(request.user, "customer_profile", None)
        if request.user.role != "CUSTOMER" or customer_profile is None:
            raise DomainError("Recommendations are only available for customer accounts.", code="CUSTOMER_ONLY")
        movies = RecommendationService.recommend_for_customer(customer_profile)
        serializer = MovieListSerializer(movies, many=True, context=self.get_serializer_context())
        return Response(serializer.data)
