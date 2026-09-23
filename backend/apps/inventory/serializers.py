from rest_framework import serializers
from .models import StockAdjustment


class StockAdjustmentDTO(serializers.ModelSerializer):
    class Meta:
        model = StockAdjustment
        fields = ["id", "variant", "delta", "reason", "note", "created_at"]
        read_only_fields = ["id", "created_at"]


class CreateStockAdjustmentRequest(serializers.Serializer):
    variant = serializers.UUIDField()
    delta = serializers.IntegerField()
    reason = serializers.ChoiceField(choices=StockAdjustment.Reason.choices)
    note = serializers.CharField(required=False, allow_blank=True, max_length=255)
