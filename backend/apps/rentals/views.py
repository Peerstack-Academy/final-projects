from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.shared.exceptions import DomainError

from .models import Rental
from .serializers import CreateRentalRequestSerializer, RentalSerializer
from .services import RentalService


class RentalViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    Customer: checkout (create) and view only their own rentals.
    Staff: view rentals touching their own branch's copies (spec 4.2 —
    "View active rental queues... overdue returns", branch-scoped per
    section 5).
    Admin: full visibility, per spec 4.1.

    Status only ever changes through explicit actions (`cancel` here;
    payment confirmation lives in Phase 8; returns in Phase 9) — never a
    raw PATCH on `status`.
    """

    serializer_class = RentalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Rental.objects.none()
        RentalService.flag_overdue_rentals()

        queryset = Rental.objects.select_related("customer").prefetch_related("items__movie_copy__movie")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        if user.role == "STAFF":
            staff_profile = getattr(user, "staff_profile", None)
            if staff_profile is None:
                return queryset.none()
            return queryset.filter(items__movie_copy__branch=staff_profile.branch).distinct()
        customer_profile = getattr(user, "customer_profile", None)
        if customer_profile is None:
            return queryset.none()
        return queryset.filter(customer=customer_profile)

    def create(self, request, *args, **kwargs):
        customer_profile = getattr(request.user, "customer_profile", None)
        if request.user.role != "CUSTOMER" or customer_profile is None:
            raise DomainError("Only customers can check out rentals.", code="CUSTOMER_ONLY")

        serializer = CreateRentalRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        items = [
            {
                "reservation_id": entry["reservation"].id if entry.get("reservation") else None,
                "movie_id": entry["movie"].id if entry.get("movie") else None,
                "format_id": entry["format"].id if entry.get("format") else None,
            }
            for entry in serializer.validated_data["items"]
        ]
        rental = RentalService.checkout(
            customer_profile, items, discount_code=serializer.validated_data.get("discount_code") or None
        )
        return Response(RentalSerializer(rental).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        rental = self.get_object()
        rental = RentalService.cancel(rental.id)
        return Response(RentalSerializer(rental).data)
