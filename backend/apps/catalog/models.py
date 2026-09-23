from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.shared.models import BaseModel


class Genre(BaseModel):
    """Top-level grouping such as Action, Comedy, Drama (spec section 5/8)."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        app_label = "catalog"
        ordering = ["name"]

    def __str__(self):
        return self.name


class MovieFormat(BaseModel):
    """Rentable format a movie/copy can come in, e.g. DVD, Blu-ray, Digital."""

    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        app_label = "catalog"
        ordering = ["name"]

    def __str__(self):
        return self.name


class AgeRating(BaseModel):
    """Content age rating, e.g. G, PG, PG-13, R, NC-17."""

    name = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True, default="")
    minimum_age = models.PositiveSmallIntegerField(default=0)
    # Explicit sort order so ratings display G -> PG -> ... -> NC-17,
    # independent of alphabetical or creation order.
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        app_label = "catalog"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class Movie(BaseModel):
    """
    Reusable catalog item (spec section 5/8), e.g. Inception. A movie can
    have many rentable MovieCopy rows (see apps.inventory) across branches
    and digital pools — the copy is what actually gets rented, not the
    Movie record itself.
    """

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"
        ARCHIVED = "ARCHIVED", "Archived"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    release_year = models.PositiveSmallIntegerField()
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=0,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("10"))],
        help_text="Aggregate rating out of 10, recalculated from reviews in Phase 10.",
    )
    duration_minutes = models.PositiveSmallIntegerField()
    poster = models.ImageField(upload_to="posters/", blank=True, null=True)
    trailer_url = models.URLField(blank=True, default="")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)

    genre = models.ForeignKey(Genre, on_delete=models.PROTECT, related_name="movies")
    age_rating = models.ForeignKey(AgeRating, on_delete=models.PROTECT, related_name="movies")

    class Meta:
        app_label = "catalog"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["release_year"]),
            models.Index(fields=["status"]),
            models.Index(fields=["title"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.release_year})"


class MovieCastMember(BaseModel):
    """One actor/character credit on a movie, ordered by billing."""

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="cast_members")
    actor_name = models.CharField(max_length=200)
    character_name = models.CharField(max_length=200, blank=True, default="")
    photo_url = models.URLField(blank=True, default="")
    billing_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        app_label = "catalog"
        ordering = ["billing_order"]

    def __str__(self):
        return f"{self.actor_name} as {self.character_name} in {self.movie.title}"
