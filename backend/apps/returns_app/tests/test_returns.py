from datetime import timedelta

from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.inventory.models import MovieCopy
from apps.payments.models import Payment
from apps.payments.providers import ChargeResult, PaymentProvider
from apps.payments.services import PaymentService
from apps.rentals.models import Rental
from apps.rentals.services import RentalService
from apps.shared.test_utils import create_branch, create_customer, create_format, create_movie, create_movie_copy, create_rental_price, create_staff

TEST_CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


class FakeSucceedingProvider(PaymentProvider):
    name = "stripe"

    def charge(self, amount, currency, payment_method_token):
        return ChargeResult(success=True, reference="pi_returns_test")


@override_settings(CACHES=TEST_CACHES)
class ReturnProcessingTests(TestCase):
    def setUp(self):
        PaymentService.PROVIDER_REGISTRY[Payment.Provider.STRIPE] = FakeSucceedingProvider

        self.client = APIClient()
        self.branch = create_branch()
        self.other_branch = create_branch("Other Branch")
        self.movie = create_movie()
        fmt = create_format()
        self.copy_a = create_movie_copy(movie=self.movie, fmt=fmt, branch=self.branch)
        self.copy_b = create_movie_copy(movie=self.movie, fmt=fmt, branch=self.branch)
        create_rental_price(self.movie, fmt, rental_price="3.00", late_fee="0.80", duration_days=5)

        _, self.customer_profile = create_customer()
        self.client.force_authenticate(user=self.customer_profile.user)
        checkout = self.client.post(
            "/api/rentals/", {"items": [{"movie": str(self.movie.id)}, {"movie": str(self.movie.id)}]}, format="json"
        )
        self.rental_id = checkout.data["id"]
        self.item_copy_ids = [item["movie_copy"] for item in checkout.data["items"]]
        self.client.post(
            "/api/payments/", {"rental": self.rental_id, "provider": "STRIPE", "payment_method_token": "pm_x"}, format="json"
        )

        _, self.staff_profile = create_staff(email="staff@test.com", branch=self.branch)
        _, self.other_staff_profile = create_staff(email="other@test.com", branch=self.other_branch)

    def test_staff_from_other_branch_cannot_process_return(self):
        self.client.force_authenticate(user=self.other_staff_profile.user)
        response = self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[0], "condition": "GOOD"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_good_return_on_time_has_no_late_fee_and_frees_copy(self):
        self.client.force_authenticate(user=self.staff_profile.user)
        response = self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[0], "condition": "GOOD"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(str(response.data["late_fee"]), "0.00")

        copy = MovieCopy.objects.get(id=self.item_copy_ids[0])
        self.assertEqual(copy.status, MovieCopy.Status.AVAILABLE)

    def test_partial_return_keeps_rental_rented(self):
        self.client.force_authenticate(user=self.staff_profile.user)
        self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[0], "condition": "GOOD"},
            format="json",
        )
        rental_response = self.client.get(f"/api/rentals/{self.rental_id}/")
        self.assertEqual(rental_response.data["status"], "RENTED")

    def test_returning_same_copy_twice_fails(self):
        self.client.force_authenticate(user=self.staff_profile.user)
        self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[0], "condition": "GOOD"},
            format="json",
        )
        response = self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[0], "condition": "GOOD"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["code"], "COPY_NOT_PART_OF_RENTAL")

    def test_late_damaged_return_calculates_fee_and_completes_rental(self):
        Rental.objects.filter(id=self.rental_id).update(
            due_date=timezone.now() - timedelta(days=3), status=Rental.Status.OVERDUE
        )
        self.client.force_authenticate(user=self.staff_profile.user)

        first = self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[0], "condition": "GOOD"},
            format="json",
        )
        # due_date is shared at the rental level, so returning ANY item after
        # it has passed counts as late for that item too -- not just the one
        # explicitly marked DAMAGED.
        self.assertEqual(str(first.data["late_fee"]), "2.40")

        second = self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[1], "condition": "DAMAGED", "notes": "cracked"},
            format="json",
        )
        self.assertEqual(str(second.data["late_fee"]), "2.40")  # 3 days x 0.80
        self.assertEqual(second.data["late_days"], 3)

        copy_b = MovieCopy.objects.get(id=self.item_copy_ids[1])
        self.assertEqual(copy_b.status, MovieCopy.Status.DAMAGED)

        rental_response = self.client.get(f"/api/rentals/{self.rental_id}/")
        self.assertEqual(rental_response.data["status"], "RETURNED")
        # Both items were late: 2.40 (copy A, GOOD-but-late) + 2.40 (copy B, DAMAGED) = 4.80
        self.assertEqual(str(rental_response.data["late_fee_amount"]), "4.80")

    def test_returned_copy_can_be_rented_again(self):
        self.client.force_authenticate(user=self.staff_profile.user)
        self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[0], "condition": "GOOD"},
            format="json",
        )
        self.client.force_authenticate(user=self.customer_profile.user)
        response = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        self.assertEqual(response.status_code, 201)

    def test_customer_can_view_but_not_create_return(self):
        self.client.force_authenticate(user=self.customer_profile.user)
        list_response = self.client.get("/api/returns/")
        self.assertEqual(list_response.status_code, 200)

        create_response = self.client.post(
            "/api/returns/",
            {"rental": self.rental_id, "movie_copy": self.item_copy_ids[0], "condition": "GOOD"},
            format="json",
        )
        self.assertEqual(create_response.status_code, 403)
