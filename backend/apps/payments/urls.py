"""payments module API routes — implemented in Phase 8."""
from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "payments"

router = DefaultRouter()
router.register("", views.PaymentViewSet, basename="payment")

urlpatterns = [
    path("webhooks/stripe/", views.stripe_webhook, name="stripe-webhook"),
    path("webhooks/paypal/", views.paypal_webhook, name="paypal-webhook"),
] + router.urls
