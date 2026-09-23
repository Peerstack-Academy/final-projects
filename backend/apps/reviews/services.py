from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.db.models import Avg
from django.utils import timezone

from apps.catalog.models import Movie
from apps.shared.exceptions import DomainError

from .models import MovieReview


class DuplicateReviewError(DomainError):
    status_code = 409
    code = "DUPLICATE_REVIEW"
    default_message = "You have already reviewed this movie."


class ReviewService:
    @staticmethod
    @transaction.atomic
    def recalculate_movie_rating(movie_id):
        """
        Recomputes Movie.rating as the average of active, non-flagged
        reviews (spec section 8: rating is derived, not directly settable).
        Called after every review create/update/archive/moderate.
        """
        avg = MovieReview.objects.filter(movie_id=movie_id, is_archived=False, is_flagged=False).aggregate(
            avg=Avg("rating")
        )["avg"]
        new_rating = Decimal(str(avg)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) if avg else Decimal("0")
        Movie.objects.filter(id=movie_id).update(rating=new_rating)
        return new_rating

    @staticmethod
    @transaction.atomic
    def create_review(customer_profile, movie_id, rating, comment=""):
        if MovieReview.objects.filter(customer=customer_profile, movie_id=movie_id, is_archived=False).exists():
            raise DuplicateReviewError()
        review = MovieReview.objects.create(
            customer=customer_profile, movie_id=movie_id, rating=rating, comment=comment
        )
        ReviewService.recalculate_movie_rating(movie_id)
        return review

    @staticmethod
    @transaction.atomic
    def update_review(review, rating=None, comment=None):
        if rating is not None:
            review.rating = rating
        if comment is not None:
            review.comment = comment
        review.save(update_fields=["rating", "comment", "updated_at"])
        ReviewService.recalculate_movie_rating(review.movie_id)
        return review

    @staticmethod
    @transaction.atomic
    def delete_review(review):
        movie_id = review.movie_id
        review.archive()
        ReviewService.recalculate_movie_rating(movie_id)

    @staticmethod
    @transaction.atomic
    def moderate_review(review, is_flagged, moderator_user):
        review.is_flagged = is_flagged
        review.moderated_by = moderator_user
        review.moderated_at = timezone.now()
        review.save(update_fields=["is_flagged", "moderated_by", "moderated_at", "updated_at"])
        ReviewService.recalculate_movie_rating(review.movie_id)
        return review
