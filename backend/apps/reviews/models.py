from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.shared.models import BaseModel


class MovieReview(BaseModel):
    """
    Customer rating + comment on a movie (spec section 5/16). Rating is
    1-10 to match Movie.rating's aggregate scale. Moderation hides a review
    from public listings without destroying it (`is_flagged`), preserving
    history — consistent with the rest of the system never hard-deleting.
    """

    customer = models.ForeignKey("customers.CustomerProfile", on_delete=models.CASCADE, related_name="reviews")
    movie = models.ForeignKey("catalog.Movie", on_delete=models.CASCADE, related_name="reviews")

    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    comment = models.TextField(blank=True, default="")

    is_flagged = models.BooleanField(default=False, help_text="Hidden from public listings by admin moderation.")
    moderated_by = models.ForeignKey(
        "users.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="moderated_reviews"
    )
    moderated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "reviews"
        ordering = ["-created_at"]
        constraints = [
            # One active review per customer per movie (spec section 16).
            models.UniqueConstraint(
                fields=["customer", "movie"],
                condition=models.Q(is_archived=False),
                name="one_active_review_per_customer_movie",
            )
        ]
        indexes = [models.Index(fields=["movie", "is_flagged"])]

    def __str__(self):
        return f"Review({self.customer_id} -> {self.movie_id}, {self.rating}/10)"


class Wishlist(BaseModel):
    """A customer's saved-for-later movie list (spec section 17)."""

    customer = models.ForeignKey("customers.CustomerProfile", on_delete=models.CASCADE, related_name="wishlist_items")
    movie = models.ForeignKey("catalog.Movie", on_delete=models.CASCADE, related_name="wishlisted_by")

    class Meta:
        app_label = "reviews"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "movie"],
                condition=models.Q(is_archived=False),
                name="one_active_wishlist_entry_per_customer_movie",
            )
        ]

    def __str__(self):
        return f"Wishlist({self.customer_id} -> {self.movie_id})"
