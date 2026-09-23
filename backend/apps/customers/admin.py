from django.contrib import admin

from .models import CustomerProfile


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ["customer_number", "first_name", "last_name", "user", "pickup_branch", "is_archived"]
    search_fields = ["first_name", "last_name", "customer_number", "user__email"]
    list_filter = ["pickup_branch", "is_archived"]
