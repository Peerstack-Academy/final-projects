from django.contrib import admin

from .models import ReturnRecord


@admin.register(ReturnRecord)
class ReturnRecordAdmin(admin.ModelAdmin):
    list_display = ["rental", "movie_copy", "condition", "late_days", "late_fee", "processed_by", "returned_at"]
    list_filter = ["condition"]
    search_fields = ["rental__checkout_reference", "movie_copy__barcode"]
