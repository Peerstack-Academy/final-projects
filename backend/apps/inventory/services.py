from django.db import transaction
from apps.shared.exceptions import DomainError
from apps.catalog.models import ProductVariant
from .models import StockAdjustment, LOW_STOCK_THRESHOLD


class InventoryService:
    @staticmethod
    @transaction.atomic
    def adjust_stock(variant, delta: int, reason: str, note: str = "") -> StockAdjustment:
        variant_id = variant
        variant = ProductVariant.objects.select_for_update().get(id=variant_id)
        new_quantity = variant.stock_quantity + delta
        if new_quantity < 0:
            raise DomainError("Stock adjustment would result in negative inventory.")
        variant.stock_quantity = new_quantity
        variant.save(update_fields=["stock_quantity"])
        return StockAdjustment.objects.create(variant=variant, delta=delta, reason=reason, note=note)

    @staticmethod
    def low_stock_variants():
        return ProductVariant.objects.filter(stock_quantity__lte=LOW_STOCK_THRESHOLD, is_deleted=False)
