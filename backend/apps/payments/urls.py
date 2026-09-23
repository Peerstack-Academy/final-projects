from django.urls import path
from .views import CreatePaymentView, RefundPaymentView

app_name = "payments"

urlpatterns = [
    path("", CreatePaymentView.as_view(), name="create"),
    path("<uuid:payment_id>/refund/", RefundPaymentView.as_view(), name="refund"),
]
