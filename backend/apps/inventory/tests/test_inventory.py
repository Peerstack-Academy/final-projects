from decimal import Decimal

from django.db import transaction
from django.test import TestCase, TransactionTestCase
from rest_framework.test import APIClient

from apps.inventory.models import MovieCopy, RentalPrice
from apps.inventory.services import AvailabilityService, CopyUnavailableError
from apps.shared.test_utils import (
    create_admin,
    create_branch,
    create_format,
    create_movie,
    create_movie_copy,
    create_rental_price,
)


class MovieCopyValidationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin()
        self.movie = create_movie()
        self.fmt = create_format()
        self.branch = create_branch()

    def test_physical_copy_requires_branch(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/movie-copies/",
            {
                "movie": str(self.movie.id),
                "format": str(self.fmt.id),
                "copy_type": "PHYSICAL_COPY",
                "copy_role": "BRANCH_COPY",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_digital_license_rejects_branch(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/movie-copies/",
            {
                "movie": str(self.movie.id),
                "format": str(self.fmt.id),
                "branch": str(self.branch.id),
                "copy_type": "DIGITAL_LICENSE",
                "copy_role": "DIGITAL_LICENSE",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_set_status_action_transitions_copy(self):
        copy = create_movie_copy(movie=self.movie, fmt=self.fmt, branch=self.branch)
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(f"/api/movie-copies/{copy.id}/set-status/", {"status": "DAMAGED"}, format="json")
        self.assertEqual(response.status_code, 200)
        copy.refresh_from_db()
        self.assertEqual(copy.status, MovieCopy.Status.DAMAGED)


class RentalPriceUniquenessTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin()
        self.movie = create_movie()
        self.fmt = create_format()

    def test_only_one_current_price_per_movie_format(self):
        create_rental_price(self.movie, self.fmt)
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/rental-prices/",
            {"movie": str(self.movie.id), "format": str(self.fmt.id), "rental_price": "9.99"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_db_constraint_also_enforces_uniqueness(self):
        """Belt-and-suspenders: the DB-level constraint, not just serializer validation."""
        create_rental_price(self.movie, self.fmt)
        with self.assertRaises(Exception):
            with transaction.atomic():
                RentalPrice.objects.create(
                    movie=self.movie, format=self.fmt, rental_price=Decimal("5.00"), is_current=True
                )


class AvailabilityLockingTests(TransactionTestCase):
    """Uses TransactionTestCase (not TestCase) because select_for_update semantics
    only behave correctly with real transactions, not Django's test-wrapping rollback."""

    def test_locks_and_returns_an_available_copy(self):
        movie = create_movie()
        copy = create_movie_copy(movie=movie)
        with transaction.atomic():
            locked = AvailabilityService.get_available_copy_for_update(movie.id)
            self.assertEqual(locked.id, copy.id)

    def test_raises_when_no_copies_available(self):
        movie = create_movie()
        with self.assertRaises(CopyUnavailableError):
            with transaction.atomic():
                AvailabilityService.get_available_copy_for_update(movie.id)

    def test_unrentable_statuses_are_excluded(self):
        movie = create_movie()
        create_movie_copy(movie=movie, status=MovieCopy.Status.DAMAGED)
        create_movie_copy(movie=movie, status=MovieCopy.Status.RENTED)
        with self.assertRaises(CopyUnavailableError):
            with transaction.atomic():
                AvailabilityService.get_available_copy_for_update(movie.id)
