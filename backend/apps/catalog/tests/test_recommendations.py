from decimal import Decimal

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.catalog.models import Movie
from apps.catalog.services import RecommendationService
from apps.payments.models import Payment
from apps.payments.providers import ChargeResult, PaymentProvider
from apps.payments.services import PaymentService
from apps.shared.test_utils import (
    create_admin,
    create_age_rating,
    create_customer,
    create_genre,
    create_movie,
    create_movie_copy,
    create_rental_price,
)

TEST_CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


class FakeSucceedingProvider(PaymentProvider):
    name = "stripe"

    def charge(self, amount, currency, payment_method_token):
        return ChargeResult(success=True, reference="pi_reco_test")


@override_settings(CACHES=TEST_CACHES)
class RecommendationEngineTests(TestCase):
    def setUp(self):
        PaymentService.PROVIDER_REGISTRY[Payment.Provider.STRIPE] = FakeSucceedingProvider
        self.client = APIClient()
        self.admin = create_admin()
        _, self.customer_profile = create_customer()

    def _rent_and_pay(self, movie):
        copy = create_movie_copy(movie=movie)
        create_rental_price(movie, copy.format, rental_price="2.00", deposit="0")
        self.client.force_authenticate(user=self.customer_profile.user)
        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(movie.id)}]}, format="json")
        self.client.post(
            "/api/payments/",
            {"rental": checkout.data["id"], "provider": "STRIPE", "payment_method_token": "pm_x"},
            format="json",
        )

    def test_new_customer_gets_top_rated_movies(self):
        """No rental history yet -- falls back to overall top-rated published movies."""
        age = create_age_rating()
        genre = create_genre()
        low = create_movie(genre=genre, age_rating=age, title="Low Rated", rating=Decimal("3.0"))
        high = create_movie(genre=genre, age_rating=age, title="High Rated", rating=Decimal("9.0"))

        recommendations = RecommendationService.recommend_for_customer(self.customer_profile)
        titles = [m.title for m in recommendations]
        self.assertIn("High Rated", titles)
        self.assertEqual(titles.index("High Rated") < titles.index("Low Rated"), True)

    def test_recommends_from_most_rented_genre_excluding_already_rented(self):
        action_genre = create_genre("ActionReco")
        comedy_genre = create_genre("ComedyReco")
        age = create_age_rating()

        rented_action = create_movie(genre=action_genre, age_rating=age, title="Rented Action")
        self._rent_and_pay(rented_action)

        other_action = create_movie(genre=action_genre, age_rating=age, title="Other Action", rating=Decimal("7.0"))
        comedy_movie = create_movie(genre=comedy_genre, age_rating=age, title="Some Comedy", rating=Decimal("9.0"))

        recommendations = RecommendationService.recommend_for_customer(self.customer_profile, limit=5)
        titles = [m.title for m in recommendations]

        self.assertNotIn("Rented Action", titles)  # already rented -- never recommend it again
        self.assertIn("Other Action", titles)  # same genre as rental history

    def test_recommended_endpoint_requires_customer_role(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get("/api/movies/recommended/")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["code"], "CUSTOMER_ONLY")

    def test_recommended_endpoint_returns_movie_list_shape(self):
        create_movie(rating=Decimal("8.0"))
        self.client.force_authenticate(user=self.customer_profile.user)
        response = self.client.get("/api/movies/recommended/")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.data, list)
        if response.data:
            self.assertIn("title", response.data[0])
