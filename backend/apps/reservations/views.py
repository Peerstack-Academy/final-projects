from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.shared.exceptions import DomainError

from .models import Reservation
from .serializers import CreateReservationRequestSerializer, ReservationSerializer
from .services import ReservationService


class ReservationViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    Customer: create reservations for themselves; view only their own.
    Staff: view reservations for copies at their own branch (spec section
    4.2 "Manage reservations", scoped by branch per section 5).
    Admin: full visibility.

    There's no generic update/destroy — a reservation only ever transitions
    via the explicit `cancel` action (and, in Phase 7, fulfillment into a
    rental), never a raw PATCH.
    """

    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Reservation.objects.none()
        # Lazily release any holds that have expired before we answer any
        # read, so status/availability shown to the caller is never stale.
        ReservationService.expire_stale_reservations()

        queryset = Reservation.objects.select_related("customer", "movie", "movie_copy", "movie_copy__branch")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        if user.role == "STAFF":
            staff_profile = getattr(user, "staff_profile", None)
            if staff_profile is None:
                return queryset.none()
            return queryset.filter(movie_copy__branch=staff_profile.branch)
        # CUSTOMER
        customer_profile = getattr(user, "customer_profile", None)
        if customer_profile is None:
            return queryset.none()
        return queryset.filter(customer=customer_profile)

    def create(self, request, *args, **kwargs):
        customer_profile = getattr(request.user, "customer_profile", None)
        if request.user.role != "CUSTOMER" or customer_profile is None:
            raise DomainError("Only customers can create reservations.", code="CUSTOMER_ONLY")

        serializer = CreateReservationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reservation = ReservationService.create_reservation(
            customer_profile=customer_profile,
            movie_id=serializer.validated_data["movie"].id,
            format_id=serializer.validated_data.get("format").id
            if serializer.validated_data.get("format")
            else None,
        )
        return Response(ReservationSerializer(reservation).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        reservation = self.get_object()  # ownership/branch scoping enforced by get_queryset
        reservation = ReservationService.cancel_reservation(reservation.id)
        return Response(ReservationSerializer(reservation).data)
