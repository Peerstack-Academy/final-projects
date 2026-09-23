from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.shared.exceptions import DomainError, PermissionDeniedError
from apps.shared.permissions import IsAdmin

from .models import MovieReview, Wishlist
from .serializers import (
    ModerateReviewRequestSerializer,
    MovieReviewSerializer,
    SubmitMovieReviewRequestSerializer,
    UpdateMovieReviewRequestSerializer,
    WishlistSerializer,
)
from .services import ReviewService


class MovieReviewViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """
    Public: browse non-flagged reviews (optionally filtered by ?movie=).
    Customer: create their own review (one per movie), update/delete only
    their own. Admin: full visibility including flagged reviews, plus the
    `moderate` action.
    """

    serializer_class = MovieReviewSerializer
    filterset_fields = ["movie"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action == "moderate":
            return [IsAuthenticated(), IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        queryset = MovieReview.objects.select_related("customer", "movie")
        user = self.request.user
        if user.is_authenticated and user.role == "ADMIN":
            return queryset
        # Public/customers/staff: only non-flagged reviews are visible,
        # except a customer can also see their own flagged review.
        if user.is_authenticated and getattr(user, "customer_profile", None):
            from django.db.models import Q

            return queryset.filter(Q(is_flagged=False) | Q(customer=user.customer_profile))
        return queryset.filter(is_flagged=False)

    def create(self, request, *args, **kwargs):
        customer_profile = getattr(request.user, "customer_profile", None)
        if request.user.role != "CUSTOMER" or customer_profile is None:
            raise DomainError("Only customers can submit reviews.", code="CUSTOMER_ONLY")

        serializer = SubmitMovieReviewRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = ReviewService.create_review(
            customer_profile=customer_profile,
            movie_id=serializer.validated_data["movie"].id,
            rating=serializer.validated_data["rating"],
            comment=serializer.validated_data.get("comment", ""),
        )
        return Response(MovieReviewSerializer(review).data, status=status.HTTP_201_CREATED)

    def _assert_owner_or_admin(self, request, review):
        if request.user.role == "ADMIN":
            return
        customer_profile = getattr(request.user, "customer_profile", None)
        if customer_profile is None or review.customer_id != customer_profile.id:
            raise PermissionDeniedError("This review does not belong to you.")

    def update(self, request, *args, **kwargs):
        review = self.get_object()
        self._assert_owner_or_admin(request, review)
        serializer = UpdateMovieReviewRequestSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        review = ReviewService.update_review(
            review,
            rating=serializer.validated_data.get("rating"),
            comment=serializer.validated_data.get("comment"),
        )
        return Response(MovieReviewSerializer(review).data)

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        review = self.get_object()
        self._assert_owner_or_admin(request, review)
        ReviewService.delete_review(review)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin])
    def moderate(self, request, pk=None):
        review = self.get_object()
        serializer = ModerateReviewRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = ReviewService.moderate_review(review, serializer.validated_data["is_flagged"], request.user)
        return Response(MovieReviewSerializer(review).data)


class WishlistViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """A customer can only ever see/modify their own wishlist (spec section 17)."""

    serializer_class = WishlistSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        customer_profile = getattr(self.request.user, "customer_profile", None)
        if customer_profile is None:
            return Wishlist.objects.none()
        return Wishlist.objects.filter(customer=customer_profile).select_related("movie")

    def create(self, request, *args, **kwargs):
        customer_profile = getattr(request.user, "customer_profile", None)
        if request.user.role != "CUSTOMER" or customer_profile is None:
            raise DomainError("Only customers have a wishlist.", code="CUSTOMER_ONLY")

        serializer = WishlistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        movie = serializer.validated_data["movie"]

        if Wishlist.objects.filter(customer=customer_profile, movie=movie, is_archived=False).exists():
            raise DomainError("This movie is already on your wishlist.", code="ALREADY_WISHLISTED")

        entry = Wishlist.objects.create(customer=customer_profile, movie=movie)
        return Response(WishlistSerializer(entry).data, status=status.HTTP_201_CREATED)

    def perform_destroy(self, instance):
        instance.archive()
