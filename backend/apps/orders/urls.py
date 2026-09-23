from django.urls import path
from .views import (
    CheckoutView, MyOrdersView, SellerOrdersView, AdminOrdersView,
    OrderDetailView, OrderStatusUpdateView, OrderCancelView,
)

app_name = "orders"

urlpatterns = [
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("mine/", MyOrdersView.as_view(), name="mine"),
    path("seller/", SellerOrdersView.as_view(), name="seller"),
    path("admin/", AdminOrdersView.as_view(), name="admin"),
    path("<uuid:order_id>/", OrderDetailView.as_view(), name="detail"),
    path("<uuid:order_id>/status/", OrderStatusUpdateView.as_view(), name="status"),
    path("<uuid:order_id>/cancel/", OrderCancelView.as_view(), name="cancel"),
]
