from django.contrib import admin

from .models import Rental, RentalItem


class RentalItemInline(admin.TabularInline):
    model = RentalItem
    extra = 0


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = ["checkout_reference", "customer", "status", "total_amount", "due_date"]
    list_filter = ["status"]
    search_fields = ["checkout_reference", "customer__customer_number"]
    inlines = [RentalItemInline]
