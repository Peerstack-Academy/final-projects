from django.contrib import admin

from .models import AgeRating, Genre, Movie, MovieFormat


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "release_year", "genre", "age_rating", "status", "is_archived"]
    search_fields = ["title"]
    list_filter = ["status", "genre", "age_rating", "is_archived"]


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active", "is_archived", "created_at"]
    search_fields = ["name"]


@admin.register(MovieFormat)
class MovieFormatAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active", "is_archived", "created_at"]
    search_fields = ["name"]


@admin.register(AgeRating)
class AgeRatingAdmin(admin.ModelAdmin):
    list_display = ["name", "minimum_age", "sort_order", "is_active", "is_archived"]
    ordering = ["sort_order"]
