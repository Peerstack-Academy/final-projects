from rest_framework import serializers

from .models import CustomerMembership, DiscountCode, MembershipPlan


class MembershipPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = MembershipPlan
        fields = [
            "id", "name", "description", "monthly_price", "rental_discount_percent",
            "max_active_rentals", "is_active", "is_archived", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "is_active", "is_archived", "created_at", "updated_at"]


class CustomerMembershipSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source="plan.name", read_only=True)
    discount_percent = serializers.DecimalField(source="plan.rental_discount_percent", read_only=True, max_digits=5, decimal_places=2)
    customer_number = serializers.CharField(source="customer.customer_number", read_only=True)

    class Meta:
        model = CustomerMembership
        fields = [
            "id", "customer", "customer_number", "plan", "plan_name", "discount_percent",
            "status", "started_at", "ends_at", "cancelled_at", "created_at",
        ]
        read_only_fields = fields


class SubscribeRequestSerializer(serializers.Serializer):
    plan = serializers.PrimaryKeyRelatedField(queryset=MembershipPlan.objects.filter(is_archived=False))


class DiscountCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscountCode
        fields = [
            "id", "code", "description", "discount_type", "discount_value",
            "valid_from", "valid_until", "max_redemptions", "times_redeemed",
            "is_active", "is_archived", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "times_redeemed", "is_active", "is_archived", "created_at", "updated_at"]

    def validate_code(self, value):
        return value.strip().upper()
