from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from apps.catalog.models import Movie
from apps.users.models import User


class SeedDataCommandTests(TestCase):
    def test_seed_data_creates_demo_accounts_and_movies(self):
        out = StringIO()
        call_command("seed_data", stdout=out)

        self.assertTrue(User.objects.filter(email="admin@demo.com", role=User.Role.ADMIN).exists())
        self.assertTrue(User.objects.filter(email="staff@demo.com", role=User.Role.STAFF).exists())
        self.assertTrue(User.objects.filter(email="customer@demo.com", role=User.Role.CUSTOMER).exists())
        self.assertGreaterEqual(Movie.objects.count(), 6)

    def test_seed_data_is_idempotent(self):
        """Spec section 30: safe to run repeatedly without erroring or duplicating."""
        call_command("seed_data", stdout=StringIO())
        call_command("seed_data", stdout=StringIO())
        self.assertEqual(User.objects.filter(email="admin@demo.com").count(), 1)
        self.assertEqual(Movie.objects.count(), 6)


class ReservationExpiryCommandTests(TestCase):
    def test_command_runs_and_reports_zero_when_nothing_expired(self):
        out = StringIO()
        call_command("expire_reservations", stdout=out)
        self.assertIn("Expired 0", out.getvalue())


class OverdueRentalsCommandTests(TestCase):
    def test_command_runs_and_reports_zero_when_nothing_overdue(self):
        out = StringIO()
        call_command("flag_overdue_rentals", stdout=out)
        self.assertIn("Flagged 0", out.getvalue())
