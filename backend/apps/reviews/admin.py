from django.contrib import admin

from .models import MovieReview, Wishlist


@admin.register(MovieReview)
class MovieReviewAdmin(admin.ModelAdmin):
    list_display = ["movie", "customer", "rating", "is_flagged", "created_at"]
    list_filter = ["is_flagged", "rating"]
    search_fields = ["movie__title", "customer__customer_number"]


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ["customer", "movie", "created_at"]
    search_fields = ["customer__customer_number", "movie__title"]
