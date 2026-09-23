from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemDTO(serializers.ModelSerializer):
    sku = serializers.CharField(source="variant.sku", read_only=True)
    product_name = serializers.CharField(source="variant.product.name", read_only=True)
    seller_name = serializers.CharField(source="seller.business_name", read_only=True)
    line_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "variant", "sku", "product_name", "seller", "seller_name", "quantity", "unit_price", "line_total"]
        read_only_fields = fields


class OrderDTO(serializers.ModelSerializer):
    items = OrderItemDTO(many=True, read_only=True)
    customer_name = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "id", "order_number", "customer", "customer_name", "status",
            "subtotal", "total", "shipping_address", "items", "created_at",
        ]
        read_only_fields = ["id", "order_number", "customer", "status", "subtotal", "total", "created_at"]

    def get_customer_name(self, obj):
        return f"{obj.customer.first_name} {obj.customer.last_name}"


class CreateOrderRequest(serializers.Serializer):
    """Checkout: convert the customer's cart into an order."""
    shipping_address = serializers.CharField()


class UpdateOrderStatusRequest(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)
