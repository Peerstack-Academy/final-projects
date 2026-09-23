from django.test import TestCase
from rest_framework.test import APIClient

from apps.shared.test_utils import create_admin, create_customer


class CustomerProfileTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin()

    def test_admin_creates_customer_with_full_profile(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/customers/",
            {
                "email": "created@test.com",
                "password": "CustPass123!",
                "first_name": "Created",
                "last_name": "Customer",
                "date_of_birth": "1990-01-01",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["customer_number"].startswith("CUS-"))

    def test_customer_cannot_create_another_customer(self):
        _, profile = create_customer()
        self.client.force_authenticate(user=profile.user)
        response = self.client.post(
            "/api/customers/",
            {"email": "x@test.com", "password": "x", "first_name": "x", "last_name": "x", "date_of_birth": "2000-01-01"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_customer_can_view_and_edit_own_profile(self):
        _, profile = create_customer()
        self.client.force_authenticate(user=profile.user)

        get_response = self.client.get(f"/api/customers/{profile.id}/")
        self.assertEqual(get_response.status_code, 200)

        patch_response = self.client.patch(f"/api/customers/{profile.id}/", {"first_name": "Updated"}, format="json")
        self.assertEqual(patch_response.status_code, 200)
        self.assertEqual(patch_response.data["first_name"], "Updated")

    def test_customer_cannot_view_another_customers_profile(self):
        """404, not 403 -- a customer shouldn't even be able to confirm another id exists."""
        _, mine = create_customer(email="me@test.com")
        _, theirs = create_customer(email="them@test.com")
        self.client.force_authenticate(user=mine.user)
        response = self.client.get(f"/api/customers/{theirs.id}/")
        self.assertEqual(response.status_code, 404)

    def test_customer_cannot_list_all_customers(self):
        _, profile = create_customer()
        self.client.force_authenticate(user=profile.user)
        response = self.client.get("/api/customers/")
        self.assertEqual(response.status_code, 403)

    def test_future_date_of_birth_rejected(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/customers/",
            {"email": "baby@test.com", "password": "x", "first_name": "x", "last_name": "x", "date_of_birth": "2099-01-01"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_duplicate_email_rejected(self):
        create_customer(email="dup@test.com")
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/customers/",
            {"email": "dup@test.com", "password": "x", "first_name": "x", "last_name": "x", "date_of_birth": "1990-01-01"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
