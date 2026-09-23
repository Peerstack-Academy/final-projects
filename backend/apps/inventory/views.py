from rest_framework.response import Response
from rest_framework.views import APIView

from apps.shared.permissions import IsAdmin
from apps.catalog.serializers import ProductVariantDTO
from .serializers import StockAdjustmentDTO, CreateStockAdjustmentRequest
from .services import InventoryService


class StockAdjustmentView(APIView):
    """Admin/seller: record a stock adjustment (restock, correction, etc.)."""
    permission_classes = [IsAdmin]

    def post(self, request):
        serializer = CreateStockAdjustmentRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        adjustment = InventoryService.adjust_stock(**serializer.validated_data)
        return Response(StockAdjustmentDTO(adjustment).data, status=201)


class LowStockAlertView(APIView):
    """Admin: low-stock alerts (spec 4.1)."""
    permission_classes = [IsAdmin]

    def get(self, request):
        variants = InventoryService.low_stock_variants()
        return Response(ProductVariantDTO(variants, many=True).data)
