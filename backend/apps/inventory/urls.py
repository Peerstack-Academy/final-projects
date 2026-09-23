from django.urls import path
from .views import StockAdjustmentView, LowStockAlertView

app_name = "inventory"

urlpatterns = [
    path("adjustments/", StockAdjustmentView.as_view(), name="adjustments"),
    path("low-stock/", LowStockAlertView.as_view(), name="low-stock"),
]
