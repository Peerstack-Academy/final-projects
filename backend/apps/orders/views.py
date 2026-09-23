from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.shared.permissions import IsAdmin, IsCustomer, IsSeller
from apps.shared.pagination import DefaultPagination
from apps.cart.services import CartService
from .models import Order
from .serializers import OrderDTO, CreateOrderRequest, UpdateOrderStatusRequest
from .services import OrderService


class CheckoutView(APIView):
    """Customer: place an order from their current cart (spec 4.3)."""
    permission_classes = [IsCustomer]

    def post(self, request):
        serializer = CreateOrderRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = CartService.get_or_create_cart(request.user.customer_profile)
        order = OrderService.checkout(cart, serializer.validated_data["shipping_address"])
        return Response(OrderDTO(order).data, status=201)


class MyOrdersView(generics.ListAPIView):
    """Customer: own order history (spec 4.3)."""
    serializer_class = OrderDTO
    permission_classes = [IsCustomer]
    pagination_class = DefaultPagination

    def get_queryset(self):
        return Order.objects.filter(customer=self.request.user.customer_profile).prefetch_related("items")


class SellerOrdersView(generics.ListAPIView):
    """Seller: own order queue — orders containing at least one of their items (spec 4.2)."""
    serializer_class = OrderDTO
    permission_classes = [IsSeller]
    pagination_class = DefaultPagination

    def get_queryset(self):
        seller = self.request.user.seller_profile
        return Order.objects.filter(items__seller=seller).distinct().prefetch_related("items")


class AdminOrdersView(generics.ListAPIView):
    """Admin: review all orders (spec 4.1)."""
    serializer_class = OrderDTO
    permission_classes = [IsAdmin]
    pagination_class = DefaultPagination
    queryset = Order.objects.all().prefetch_related("items")
    filterset_fields = ["status"]


class OrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, order_id):
        order = get_object_or_404(Order, id=order_id)
        user = request.user
        if user.role == "CUSTOMER" and order.customer_id != getattr(user.customer_profile, "id", None):
            return Response({"error": {"message": "Not permitted."}}, status=403)
        if user.role == "SELLER":
            seller = getattr(user, "seller_profile", None)
            if not seller or not order.items.filter(seller=seller).exists():
                return Response({"error": {"message": "Not permitted."}}, status=403)
        return Response(OrderDTO(order).data)


class OrderStatusUpdateView(APIView):
    """Admin: transition order status (confirm, ship, cancel, refund)."""
    permission_classes = [IsAdmin]

    def patch(self, request, order_id):
        order = get_object_or_404(Order, id=order_id)
        serializer = UpdateOrderStatusRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = OrderService.transition_status(order, serializer.validated_data["status"])
        return Response(OrderDTO(order).data)


class OrderCancelView(APIView):
    """Customer: cancel their own pending order."""
    permission_classes = [IsCustomer]

    def post(self, request, order_id):
        order = get_object_or_404(Order, id=order_id, customer=request.user.customer_profile)
        order = OrderService.cancel(order)
        return Response(OrderDTO(order).data)
