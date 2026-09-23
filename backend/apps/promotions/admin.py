from django.contrib import admin

from .models import CustomerMembership, DiscountCode, MembershipPlan


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ["name", "monthly_price", "rental_discount_percent", "is_archived"]


@admin.register(CustomerMembership)
class CustomerMembershipAdmin(admin.ModelAdmin):
    list_display = ["customer", "plan", "status", "started_at", "ends_at"]
    list_filter = ["status", "plan"]


@admin.register(DiscountCode)
class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = ["code", "discount_type", "discount_value", "times_redeemed", "max_redemptions", "is_archived"]
    search_fields = ["code"]
