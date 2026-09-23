from datetime import timedelta

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.inventory.models import MovieCopy
from apps.reservations.models import Reservation
from apps.reservations.services import ReservationService
from apps.shared.test_utils import create_branch, create_customer, create_movie, create_movie_copy, create_staff

TEST_CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


@override_settings(CACHES=TEST_CACHES)
class ReservationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.movie = create_movie()
        self.copy = create_movie_copy(movie=self.movie)
        _, self.customer_profile = create_customer()

    def test_create_reservation_locks_the_copy(self):
        self.client.force_authenticate(user=self.customer_profile.user)
        response = self.client.post("/api/reservations/", {"movie": str(self.movie.id)}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "ACTIVE")

        self.copy.refresh_from_db()
        self.assertEqual(self.copy.status, MovieCopy.Status.RESERVED)

    def test_second_reservation_on_single_copy_movie_fails(self):
        self.client.force_authenticate(user=self.customer_profile.user)
        self.client.post("/api/reservations/", {"movie": str(self.movie.id)}, format="json")

        response = self.client.post("/api/reservations/", {"movie": str(self.movie.id)}, format="json")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "COPY_UNAVAILABLE")

    def test_cancel_releases_the_copy(self):
        self.client.force_authenticate(user=self.customer_profile.user)
        create_response = self.client.post("/api/reservations/", {"movie": str(self.movie.id)}, format="json")
        reservation_id = create_response.data["id"]

        cancel_response = self.client.post(f"/api/reservations/{reservation_id}/cancel/")
        self.assertEqual(cancel_response.status_code, 200)

        self.copy.refresh_from_db()
        self.assertEqual(self.copy.status, MovieCopy.Status.AVAILABLE)

    def test_cannot_cancel_twice(self):
        self.client.force_authenticate(user=self.customer_profile.user)
        create_response = self.client.post("/api/reservations/", {"movie": str(self.movie.id)}, format="json")
        reservation_id = create_response.data["id"]
        self.client.post(f"/api/reservations/{reservation_id}/cancel/")

        second_cancel = self.client.post(f"/api/reservations/{reservation_id}/cancel/")
        self.assertEqual(second_cancel.status_code, 409)

    def test_expiry_releases_copy_and_allows_new_reservation(self):
        ReservationService.create_reservation(self.customer_profile, self.movie.id)
        Reservation.objects.filter(customer=self.customer_profile).update(
            expires_at=timezone.now() - timedelta(minutes=1)
        )

        expired_count = ReservationService.expire_stale_reservations()
        self.assertEqual(expired_count, 1)

        self.copy.refresh_from_db()
        self.assertEqual(self.copy.status, MovieCopy.Status.AVAILABLE)

        # A new reservation on the now-freed copy succeeds.
        new_reservation = ReservationService.create_reservation(self.customer_profile, self.movie.id)
        self.assertEqual(new_reservation.status, Reservation.Status.ACTIVE)

    def test_staff_sees_only_own_branch_reservations(self):
        branch_a = create_branch("Branch A")
        branch_b = create_branch("Branch B")
        movie_a = create_movie(title="Movie A")
        copy_a = create_movie_copy(movie=movie_a, branch=branch_a)

        self.client.force_authenticate(user=self.customer_profile.user)
        self.client.post("/api/reservations/", {"movie": str(movie_a.id)}, format="json")

        _, staff_a = create_staff(email="staffa@test.com", branch=branch_a)
        _, staff_b = create_staff(email="staffb@test.com", branch=branch_b)

        self.client.force_authenticate(user=staff_a.user)
        response_a = self.client.get("/api/reservations/")
        self.assertEqual(response_a.data["count"], 1)

        self.client.force_authenticate(user=staff_b.user)
        response_b = self.client.get("/api/reservations/")
        self.assertEqual(response_b.data["count"], 0)
