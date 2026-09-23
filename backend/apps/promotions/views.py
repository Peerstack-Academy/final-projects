from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.shared.exceptions import DomainError
from apps.shared.permissions import IsAdminOrReadOnly
from apps.shared.views import ArchivableModelViewSet

from .models import CustomerMembership, DiscountCode, MembershipPlan
from .serializers import (
    CustomerMembershipSerializer,
    DiscountCodeSerializer,
    MembershipPlanSerializer,
    SubscribeRequestSerializer,
)
from .services import MembershipService


class MembershipPlanViewSet(ArchivableModelViewSet):
    """Public read (customers browse plans before subscribing), admin-only write."""

    queryset = MembershipPlan.objects.all()
    serializer_class = MembershipPlanSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]
    ordering_fields = ["monthly_price", "created_at"]
    filterset_fields = ["is_archived"]


class CustomerMembershipViewSet(
    mixins.CreateModelMixin, mixins.RetrieveModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet
):
    """Customer: subscribe/cancel/view own memberships. Admin: view all."""

    serializer_class = CustomerMembershipSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return CustomerMembership.objects.none()
        queryset = CustomerMembership.objects.select_related("customer", "plan")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        customer_profile = getattr(user, "customer_profile", None)
        if customer_profile is None:
            return queryset.none()
        return queryset.filter(customer=customer_profile)

    def create(self, request, *args, **kwargs):
        customer_profile = getattr(request.user, "customer_profile", None)
        if request.user.role != "CUSTOMER" or customer_profile is None:
            raise DomainError("Only customers can subscribe to a membership plan.", code="CUSTOMER_ONLY")
        serializer = SubscribeRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        membership = MembershipService.subscribe(customer_profile, serializer.validated_data["plan"].id)
        return Response(CustomerMembershipSerializer(membership).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        membership = self.get_object()
        membership = MembershipService.cancel(membership)
        return Response(CustomerMembershipSerializer(membership).data)


class DiscountCodeViewSet(ArchivableModelViewSet):
    """Admin-only in both directions — codes aren't meant to be publicly listable/guessable."""

    queryset = DiscountCode.objects.all()
    serializer_class = DiscountCodeSerializer
    search_fields = ["code"]
    ordering_fields = ["created_at", "valid_until"]
    filterset_fields = ["discount_type", "is_archived"]

    def get_permissions(self):
        from apps.shared.permissions import IsAdmin

        return [IsAuthenticated(), IsAdmin()]
