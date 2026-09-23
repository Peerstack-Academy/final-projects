from datetime import timedelta

from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.inventory.models import MovieCopy
from apps.rentals.models import Rental
from apps.rentals.services import RentalService
from apps.shared.test_utils import create_customer, create_movie, create_movie_copy, create_rental_price, create_staff

TEST_CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


@override_settings(CACHES=TEST_CACHES)
class RentalCheckoutTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.movie = create_movie()
        self.copy = create_movie_copy(movie=self.movie)
        _, self.customer_profile = create_customer()
        self.client.force_authenticate(user=self.customer_profile.user)

    def test_checkout_without_price_fails(self):
        response = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "PRICE_NOT_CONFIGURED")

    def test_checkout_computes_totals_and_holds_copy(self):
        create_rental_price(self.movie, self.copy.format, rental_price="3.50", deposit="1.00")
        response = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "PENDING_PAYMENT")
        self.assertEqual(str(response.data["subtotal"]), "3.50")
        self.assertEqual(str(response.data["total_amount"]), "4.50")

        self.copy.refresh_from_db()
        self.assertEqual(self.copy.status, MovieCopy.Status.RESERVED)

    def test_cancel_releases_copy_and_allows_recheckout(self):
        """Regression test for the Phase 7 bug: cancelling must archive the
        RentalItem so the same copy can be checked out again immediately."""
        create_rental_price(self.movie, self.copy.format)
        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        rental_id = checkout.data["id"]

        cancel_response = self.client.post(f"/api/rentals/{rental_id}/cancel/")
        self.assertEqual(cancel_response.status_code, 200)

        second_checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        self.assertEqual(second_checkout.status_code, 201)

    def test_mark_rented_sets_due_date_and_flips_copy(self):
        create_rental_price(self.movie, self.copy.format, duration_days=5)
        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        rental_id = checkout.data["id"]

        rental = RentalService.mark_rented(rental_id)
        self.assertEqual(rental.status, Rental.Status.RENTED)
        self.assertIsNotNone(rental.due_date)

        self.copy.refresh_from_db()
        self.assertEqual(self.copy.status, MovieCopy.Status.RENTED)

    def test_already_rented_cannot_be_cancelled(self):
        create_rental_price(self.movie, self.copy.format)
        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        rental_id = checkout.data["id"]
        RentalService.mark_rented(rental_id)

        response = self.client.post(f"/api/rentals/{rental_id}/cancel/")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "RENTAL_NOT_MODIFIABLE")

    def test_overdue_flagging(self):
        create_rental_price(self.movie, self.copy.format)
        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        rental_id = checkout.data["id"]
        RentalService.mark_rented(rental_id)

        Rental.objects.filter(id=rental_id).update(due_date=timezone.now() - timedelta(days=1))
        flagged_count = RentalService.flag_overdue_rentals()
        self.assertEqual(flagged_count, 1)

        rental = Rental.objects.get(id=rental_id)
        self.assertEqual(rental.status, Rental.Status.OVERDUE)

    def test_customer_cannot_view_another_customers_rental(self):
        create_rental_price(self.movie, self.copy.format)
        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        rental_id = checkout.data["id"]

        _, other_profile = create_customer(email="other@test.com")
        self.client.force_authenticate(user=other_profile.user)
        response = self.client.get(f"/api/rentals/{rental_id}/")
        self.assertEqual(response.status_code, 404)

    def test_staff_sees_only_own_branch_rentals(self):
        create_rental_price(self.movie, self.copy.format)
        self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")

        _, staff_same = create_staff(email="same@test.com", branch=self.copy.branch)
        self.client.force_authenticate(user=staff_same.user)
        same_branch_response = self.client.get("/api/rentals/")
        self.assertEqual(same_branch_response.data["count"], 1)

        _, staff_other = create_staff(email="other_staff@test.com")
        self.client.force_authenticate(user=staff_other.user)
        other_branch_response = self.client.get("/api/rentals/")
        self.assertEqual(other_branch_response.data["count"], 0)
