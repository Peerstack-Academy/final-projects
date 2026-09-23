from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["customer_number", "first_name", "last_name", "user"]
    search_fields = ["customer_number", "first_name", "last_name", "user__email"]
