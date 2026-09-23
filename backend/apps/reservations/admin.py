from django.contrib import admin

from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ["id", "customer", "movie", "movie_copy", "status", "reserved_at", "expires_at"]
    list_filter = ["status"]
    search_fields = ["customer__customer_number", "movie__title"]
