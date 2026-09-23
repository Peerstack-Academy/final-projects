from rest_framework.decorators import action
from rest_framework.response import Response

from apps.shared.permissions import IsAdminOrReadOnly
from apps.shared.views import ArchivableModelViewSet

from .models import Branch, MovieCopy, RentalPrice
from .serializers import (
    BranchSerializer,
    MovieCopySerializer,
    MovieCopyStatusUpdateSerializer,
    RentalPriceSerializer,
)


class BranchViewSet(ArchivableModelViewSet):
    queryset = Branch.objects.all()
    serializer_class = BranchSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name", "code", "city"]
    ordering_fields = ["name", "city", "created_at"]
    filterset_fields = ["city", "is_archived"]


class MovieCopyViewSet(ArchivableModelViewSet):
    """
    Public read (so customers/staff can check availability, spec section
    4.2/4.3), admin-only create/update. Status transitions to
    DAMAGED/LOST/ARCHIVED go through the dedicated `set_status` action
    rather than a raw PATCH, keeping the state machine explicit.
    """

    queryset = MovieCopy.objects.select_related("movie", "format", "branch")
    serializer_class = MovieCopySerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["movie", "format", "branch", "status", "copy_type"]
    ordering_fields = ["created_at", "status"]

    @action(detail=True, methods=["post"], url_path="set-status")
    def set_status(self, request, pk=None):
        copy = self.get_object()
        serializer = MovieCopyStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        copy.status = serializer.validated_data["status"]
        copy.save(update_fields=["status", "updated_at"])
        return Response(MovieCopySerializer(copy).data)


class RentalPriceViewSet(ArchivableModelViewSet):
    queryset = RentalPrice.objects.select_related("movie", "format")
    serializer_class = RentalPriceSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["movie", "format", "is_current"]
    ordering_fields = ["created_at", "rental_price"]
