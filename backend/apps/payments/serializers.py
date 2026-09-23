from rest_framework import serializers
from .models import Payment


class PaymentDTO(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "order", "provider", "provider_reference", "amount", "status", "created_at"]
        read_only_fields = fields


class CreatePaymentRequest(serializers.Serializer):
    """
    Client submits a provider + a pre-tokenized reference (obtained from
    Stripe.js/PayPal SDK on the frontend) — raw card data never touches
    this backend, satisfying the 'no raw card storage' requirement.
    """
    order = serializers.UUIDField()
    provider = serializers.ChoiceField(choices=Payment.Provider.choices)
    provider_reference = serializers.CharField(max_length=255)
