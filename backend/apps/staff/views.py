from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.shared.permissions import IsAdmin, IsOwner

from .models import StaffProfile
from .serializers import CreateStaffRequestSerializer, StaffProfileSerializer


class StaffProfileViewSet(viewsets.ModelViewSet):
    """
    Admin-only create/list/destroy (spec section 4.1: admins create staff
    accounts). A staff member may view/update only their own profile —
    never another staff member's, and never cross-branch.
    """

    serializer_class = StaffProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return StaffProfile.objects.none()
        queryset = StaffProfile.objects.select_related("user", "branch")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        return queryset.filter(user=user)

    def get_permissions(self):
        if self.action in ("create", "destroy", "list"):
            return [IsAdmin()]
        if self.action in ("update", "partial_update", "retrieve"):
            return [IsAuthenticated(), IsOwner()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = CreateStaffRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = serializer.save()
        return Response(StaffProfileSerializer(profile).data, status=status.HTTP_201_CREATED)

    def perform_destroy(self, instance):
        instance.user.is_active = False
        instance.user.save(update_fields=["is_active"])
        instance.archive()
