from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.shared.exceptions import PermissionDeniedError
from apps.shared.permissions import IsAdminOrStaff

from .models import ReturnRecord
from .serializers import CreateReturnRecordRequestSerializer, ReturnRecordSerializer
from .services import ReturnService


class ReturnRecordViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    Staff: process/view returns only for copies at their own branch (spec
    section 4.2 — "submit return records only for rentals handled by their
    branch or permission scope").
    Admin: full visibility, can process any return.
    Customer: read-only, only for their own rentals (spec 4.3 — "Confirm
    returns/status").
    """

    serializer_class = ReturnRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return ReturnRecord.objects.none()
        queryset = ReturnRecord.objects.select_related("rental", "movie_copy", "movie_copy__branch", "processed_by")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        if user.role == "STAFF":
            staff_profile = getattr(user, "staff_profile", None)
            if staff_profile is None:
                return queryset.none()
            return queryset.filter(movie_copy__branch=staff_profile.branch)
        customer_profile = getattr(user, "customer_profile", None)
        if customer_profile is None:
            return queryset.none()
        return queryset.filter(rental__customer=customer_profile)

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsAdminOrStaff()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = CreateReturnRecordRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        movie_copy = serializer.validated_data["movie_copy"]

        # Explicit branch-scope check for staff (spec section 5): a staff
        # member cannot process a return for a copy outside their branch.
        if request.user.role == "STAFF":
            staff_profile = getattr(request.user, "staff_profile", None)
            if staff_profile is None or movie_copy.branch_id != staff_profile.branch_id:
                raise PermissionDeniedError("This copy is outside your branch's permission scope.")

        return_record = ReturnService.process_return(
            rental_id=serializer.validated_data["rental"].id,
            movie_copy_id=movie_copy.id,
            condition=serializer.validated_data["condition"],
            processed_by_user=request.user,
            notes=serializer.validated_data.get("notes", ""),
        )
        return Response(ReturnRecordSerializer(return_record).data, status=status.HTTP_201_CREATED)
