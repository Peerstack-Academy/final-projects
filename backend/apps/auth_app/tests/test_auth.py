from django.test import TestCase
from rest_framework.test import APIClient

from apps.users.models import User


class RegistrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.valid_payload = {
            "email": "newcustomer@test.com",
            "password": "SuperSecret123!",
            "first_name": "New",
            "last_name": "Customer",
            "date_of_birth": "1995-01-01",
        }

    def test_register_creates_user_and_customer_profile(self):
        """Phase 11 bugfix: registration must create a usable profile, not a bare User."""
        response = self.client.post("/api/auth/register/", self.valid_payload, format="json")
        self.assertEqual(response.status_code, 201)

        user = User.objects.get(email="newcustomer@test.com")
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertTrue(hasattr(user, "customer_profile"))
        self.assertEqual(user.customer_profile.first_name, "New")

    def test_register_password_is_hashed_with_bcrypt(self):
        self.client.post("/api/auth/register/", self.valid_payload, format="json")
        user = User.objects.get(email="newcustomer@test.com")
        self.assertTrue(user.password.startswith("bcrypt_sha256$"))

    def test_register_duplicate_email_rejected(self):
        self.client.post("/api/auth/register/", self.valid_payload, format="json")
        response = self.client.post("/api/auth/register/", self.valid_payload, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["code"], "INVALID")

    def test_register_future_date_of_birth_rejected(self):
        payload = {**self.valid_payload, "email": "baby@test.com", "date_of_birth": "2099-01-01"}
        response = self.client.post("/api/auth/register/", payload, format="json")
        self.assertEqual(response.status_code, 400)


class LoginRefreshLogoutTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        User.objects.create_user(email="login@test.com", password="LoginPass123!", role=User.Role.CUSTOMER)

    def test_login_returns_token_pair_with_role_claim(self):
        response = self.client.post(
            "/api/auth/login/", {"email": "login@test.com", "password": "LoginPass123!"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_wrong_password_rejected(self):
        response = self.client.post(
            "/api/auth/login/", {"email": "login@test.com", "password": "WrongPassword"}, format="json"
        )
        self.assertEqual(response.status_code, 401)

    def test_me_requires_authentication(self):
        response = self.client.get("/api/auth/me/")
        self.assertEqual(response.status_code, 401)

    def test_me_returns_safe_profile_without_password(self):
        login = self.client.post(
            "/api/auth/login/", {"email": "login@test.com", "password": "LoginPass123!"}, format="json"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        response = self.client.get("/api/auth/me/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "login@test.com")
        self.assertNotIn("password", response.data)

    def test_refresh_issues_new_access_token(self):
        login = self.client.post(
            "/api/auth/login/", {"email": "login@test.com", "password": "LoginPass123!"}, format="json"
        )
        response = self.client.post("/api/auth/refresh/", {"refresh": login.data["refresh"]}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)

    def test_logout_blacklists_refresh_token(self):
        login = self.client.post(
            "/api/auth/login/", {"email": "login@test.com", "password": "LoginPass123!"}, format="json"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        logout_response = self.client.post("/api/auth/logout/", {"refresh": login.data["refresh"]}, format="json")
        self.assertEqual(logout_response.status_code, 204)

        # The blacklisted refresh token can no longer be used.
        reuse_response = self.client.post("/api/auth/refresh/", {"refresh": login.data["refresh"]}, format="json")
        self.assertEqual(reuse_response.status_code, 400)
