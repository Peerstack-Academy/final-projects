from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.shared.permissions import IsAdmin, IsOwner

from .models import CustomerProfile
from .serializers import CreateCustomerRequestSerializer, CustomerProfileSerializer


class CustomerProfileViewSet(viewsets.ModelViewSet):
    """
    Admin: full CRUD over all customer profiles (spec section 4.1).
    Customer: can only view/update their own profile (spec section 5 —
    "Customer MUST NOT access private data belonging to another customer"),
    enforced by IsOwner at the object level and by scoping the queryset.
    """

    serializer_class = CustomerProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return CustomerProfile.objects.none()
        queryset = CustomerProfile.objects.select_related("user", "pickup_branch")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        return queryset.filter(user=user)

    def get_permissions(self):
        if self.action == "create":
            return [IsAdmin()]
        if self.action in ("update", "partial_update", "retrieve"):
            return [IsAuthenticated(), IsOwner()]
        if self.action in ("destroy", "list"):
            return [IsAdmin()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = CreateCustomerRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = serializer.save()
        return Response(CustomerProfileSerializer(profile).data, status=status.HTTP_201_CREATED)

    def perform_destroy(self, instance):
        # Deactivate the linked account rather than deleting profile/history.
        instance.user.is_active = False
        instance.user.save(update_fields=["is_active"])
        instance.archive()
