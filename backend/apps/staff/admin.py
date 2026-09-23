from django.contrib import admin

from .models import StaffProfile


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ["staff_number", "first_name", "last_name", "branch", "user", "is_archived"]
    search_fields = ["first_name", "last_name", "staff_number", "user__email"]
    list_filter = ["branch", "is_archived"]
