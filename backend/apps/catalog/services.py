"""
A simple, real (not fake) content-based recommendation engine (spec
section 13 "Future expansion opportunities" — movie recommendation
engine based on rental history). No ML dependency, no hidden magic: it
looks at the genres a customer has actually rented most, and surfaces
other well-rated published movies in those genres they haven't rented
yet. Falls back to overall top-rated movies for a customer with no
rental history, so the endpoint is never empty for a new signup.
"""
from django.db.models import Count

from .models import Movie


class RecommendationService:
    @staticmethod
    def recommend_for_customer(customer_profile, limit=10):
        from apps.rentals.models import RentalItem

        rented_movie_ids = list(
            RentalItem.objects.filter(rental__customer=customer_profile, is_archived=False)
            .values_list("movie_copy__movie_id", flat=True)
            .distinct()
        )

        top_genre_ids = list(
            RentalItem.objects.filter(rental__customer=customer_profile)
            .values("movie_copy__movie__genre_id")
            .annotate(rental_count=Count("id"))
            .order_by("-rental_count")
            .values_list("movie_copy__movie__genre_id", flat=True)[:3]
        )

        base_queryset = Movie.objects.filter(status=Movie.Status.PUBLISHED, is_archived=False).exclude(
            id__in=rented_movie_ids
        )

        if top_genre_ids:
            recommended = list(
                base_queryset.filter(genre_id__in=top_genre_ids).order_by("-rating", "-created_at")[:limit]
            )
            if len(recommended) >= limit:
                return recommended
            # Not enough genre-matched movies -- top up with overall top-rated ones.
            remaining = limit - len(recommended)
            already_ids = [m.id for m in recommended]
            filler = base_queryset.exclude(id__in=already_ids).order_by("-rating", "-created_at")[:remaining]
            return recommended + list(filler)

        # No rental history yet: just the best-rated published movies.
        return list(base_queryset.order_by("-rating", "-created_at")[:limit])
