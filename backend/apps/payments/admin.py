from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["id", "rental", "provider", "status", "amount", "paid_at"]
    list_filter = ["provider", "status"]
    search_fields = ["provider_reference", "rental__checkout_reference"]
