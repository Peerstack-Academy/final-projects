from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.shared.permissions import IsAdmin
from apps.shared.pagination import DefaultPagination
from .models import Customer
from .serializers import CustomerDTO, CreateCustomerRequest, UpdateCustomerRequest
from .services import CustomerService


class RegisterCustomerView(APIView):
    """Public self-registration endpoint (spec: Auth -> optional customer registration)."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = CreateCustomerRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.register_customer(serializer.validated_data)
        return Response(CustomerDTO(customer).data, status=201)


class CustomerListView(generics.ListAPIView):
    """Admin: list all customers."""
    serializer_class = CustomerDTO
    permission_classes = [IsAdmin]
    pagination_class = DefaultPagination
    queryset = Customer.objects.select_related("user").order_by("-created_at")


class MyCustomerProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, "customer_profile", None)
        if profile is None:
            return Response({"error": {"message": "No customer profile for this account."}}, status=404)
        return Response(CustomerDTO(profile).data)

    def patch(self, request):
        profile = getattr(request.user, "customer_profile", None)
        if profile is None:
            return Response({"error": {"message": "No customer profile for this account."}}, status=404)
        serializer = UpdateCustomerRequest(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        profile = CustomerService.update_customer(profile, serializer.validated_data)
        return Response(CustomerDTO(profile).data)
