import logging

from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.shared.exceptions import DomainError, PermissionDeniedError
from apps.shared.permissions import IsAdmin

from .models import Payment
from .providers import StripePaymentProvider
from .serializers import CreatePaymentRequestSerializer, PaymentSerializer
from .services import PaymentService

logger = logging.getLogger("movie_rental")


class PaymentViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    Customer: pay for their own PENDING_PAYMENT rental.
    Admin: view all payments, issue refunds.
    """

    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Payment.objects.none()
        queryset = Payment.objects.select_related("rental", "rental__customer")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        customer_profile = getattr(user, "customer_profile", None)
        if customer_profile is None:
            return queryset.none()
        return queryset.filter(rental__customer=customer_profile)

    def create(self, request, *args, **kwargs):
        customer_profile = getattr(request.user, "customer_profile", None)
        if request.user.role != "CUSTOMER" or customer_profile is None:
            raise DomainError("Only customers can pay for their own rentals.", code="CUSTOMER_ONLY")

        serializer = CreatePaymentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rental = serializer.validated_data["rental"]
        if rental.customer_id != customer_profile.id:
            raise PermissionDeniedError("This rental does not belong to you.")

        payment = PaymentService.initiate_payment(
            rental_id=rental.id,
            provider_name=serializer.validated_data["provider"],
            payment_method_token=serializer.validated_data["payment_method_token"],
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin])
    def refund(self, request, pk=None):
        payment = self.get_object()
        payment = PaymentService.refund_payment(payment.id)
        return Response(PaymentSerializer(payment).data)


@extend_schema(exclude=True)  # server-to-server webhook, not an interactive API operation
@api_view(["POST"])
@permission_classes([AllowAny])
def stripe_webhook(request):
    """
    POST /api/payments/webhooks/stripe/ — Stripe calls this after a charge
    succeeds/fails server-side. Signature is verified locally against
    STRIPE_WEBHOOK_SECRET (no outbound network call needed to verify).
    """
    signature = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    event = StripePaymentProvider.verify_webhook(request.body, signature)

    event_type = event["type"]
    intent = event["data"]["object"]
    reference = intent.get("id")

    if event_type == "payment_intent.succeeded":
        PaymentService.handle_provider_webhook_success(reference)
    elif event_type == "payment_intent.payment_failed":
        reason = intent.get("last_payment_error", {}).get("message", "")
        PaymentService.handle_provider_webhook_failure(reference, reason)
    else:
        logger.info("Unhandled Stripe webhook event type: %s", event_type)

    return Response(status=status.HTTP_200_OK)


@extend_schema(exclude=True)  # server-to-server webhook, not an interactive API operation
@api_view(["POST"])
@permission_classes([AllowAny])
def paypal_webhook(request):
    """
    POST /api/payments/webhooks/paypal/ — PayPal's webhook verification
    requires an outbound call to PayPal's verify-webhook-signature API
    (unlike Stripe's local HMAC scheme), using PAYPAL_WEBHOOK_ID.
    """
    import requests
    from django.conf import settings

    from .providers import PayPalPaymentProvider

    provider = PayPalPaymentProvider()
    token = provider._access_token()
    verify_response = requests.post(
        f"{settings.PAYPAL_API_BASE}/v1/notifications/verify-webhook-signature",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={
            "auth_algo": request.META.get("HTTP_PAYPAL_AUTH_ALGO"),
            "cert_url": request.META.get("HTTP_PAYPAL_CERT_URL"),
            "transmission_id": request.META.get("HTTP_PAYPAL_TRANSMISSION_ID"),
            "transmission_sig": request.META.get("HTTP_PAYPAL_TRANSMISSION_SIG"),
            "transmission_time": request.META.get("HTTP_PAYPAL_TRANSMISSION_TIME"),
            "webhook_id": settings.PAYPAL_WEBHOOK_ID,
            "webhook_event": request.data,
        },
        timeout=10,
    )
    if verify_response.json().get("verification_status") != "SUCCESS":
        raise DomainError("Invalid PayPal webhook signature.", code="INVALID_WEBHOOK_SIGNATURE")

    event = request.data
    event_type = event.get("event_type")
    resource = event.get("resource", {})

    if event_type == "PAYMENT.CAPTURE.COMPLETED":
        PaymentService.handle_provider_webhook_success(resource.get("id"))
    elif event_type == "PAYMENT.CAPTURE.DENIED":
        PaymentService.handle_provider_webhook_failure(resource.get("id"), "Capture denied by PayPal.")
    else:
        logger.info("Unhandled PayPal webhook event type: %s", event_type)

    return Response(status=status.HTTP_200_OK)
