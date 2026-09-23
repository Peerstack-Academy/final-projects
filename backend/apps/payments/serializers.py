from rest_framework import serializers

from apps.rentals.models import Rental

from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id", "rental", "provider", "status", "amount", "currency",
            "provider_reference", "refund_reference", "failure_reason",
            "paid_at", "refunded_at", "created_at",
        ]
        read_only_fields = fields


class CreatePaymentRequestSerializer(serializers.Serializer):
    """
    Never accepts raw card data — only a rental to pay for, a provider
    choice, and a provider-issued payment method token created client-side
    (Stripe PaymentMethod id / PayPal Order id). Spec section 13/20/27.
    """

    rental = serializers.PrimaryKeyRelatedField(queryset=Rental.objects.filter(status=Rental.Status.PENDING_PAYMENT))
    provider = serializers.ChoiceField(choices=Payment.Provider.choices)
    payment_method_token = serializers.CharField(max_length=255)
