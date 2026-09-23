from django.contrib import admin

from .models import Branch, MovieCopy, RentalPrice


@admin.register(MovieCopy)
class MovieCopyAdmin(admin.ModelAdmin):
    list_display = ["movie", "copy_type", "status", "branch", "is_archived"]
    list_filter = ["status", "copy_type", "branch"]
    search_fields = ["movie__title", "barcode"]


@admin.register(RentalPrice)
class RentalPriceAdmin(admin.ModelAdmin):
    list_display = ["movie", "format", "rental_price", "is_current", "is_archived"]
    list_filter = ["is_current", "format"]


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "city", "country", "is_active", "is_archived"]
    search_fields = ["name", "code", "city"]
    list_filter = ["city", "country", "is_archived"]
