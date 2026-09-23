from django.db import transaction

from apps.shared.exceptions import DomainError
from apps.cart.models import Cart
from apps.cart.services import CartService
from apps.inventory.services import InventoryService
from apps.inventory.models import StockAdjustment
from .models import Order, OrderItem


class OrderService:
    @staticmethod
    @transaction.atomic
    def checkout(cart: Cart, shipping_address: str) -> Order:
        """
        Centralized order total calculation (spec section 8). Validates
        stock availability, decrements inventory, and snapshots pricing.
        """
        items = list(cart.items.select_related("variant", "variant__product").all())
        if not items:
            raise DomainError("Cannot check out an empty cart.")

        order = Order.objects.create(
            customer=cart.customer,
            shipping_address=shipping_address,
            status=Order.Status.PENDING,
        )

        subtotal = 0
        for cart_item in items:
            variant = cart_item.variant
            if variant.stock_quantity < cart_item.quantity:
                raise DomainError(f"'{variant.sku}' is out of stock or has insufficient quantity.")
            assignment = variant.product.seller_assignments.filter(is_active=True).order_by("-role").first()
            if assignment is None:
                raise DomainError(f"Product '{variant.product.name}' has no active seller.")
            unit_price = variant.effective_price
            OrderItem.objects.create(
                order=order, variant=variant, seller=assignment.seller,
                quantity=cart_item.quantity, unit_price=unit_price,
            )
            InventoryService.adjust_stock(variant.id, -cart_item.quantity, StockAdjustment.Reason.SALE)
            subtotal += unit_price * cart_item.quantity

        order.subtotal = subtotal
        order.total = subtotal  # extend here for taxes/shipping/discounts
        order.save(update_fields=["subtotal", "total"])

        CartService.clear(cart)
        return order

    @staticmethod
    def transition_status(order: Order, new_status: str) -> Order:
        if not order.can_transition_to(new_status):
            raise DomainError(f"Cannot transition order from {order.status} to {new_status}.")
        order.status = new_status
        order.save(update_fields=["status"])
        return order

    @staticmethod
    def cancel(order: Order) -> Order:
        return OrderService.transition_status(order, Order.Status.CANCELLED)
