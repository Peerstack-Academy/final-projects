from django.test import TestCase
from rest_framework.test import APIClient

from apps.shared.test_utils import create_admin, create_branch, create_staff


class StaffProfileTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin()
        self.branch = create_branch()

    def test_admin_creates_branch_scoped_staff(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/staff/",
            {
                "email": "newstaff@test.com",
                "password": "StaffPass123!",
                "first_name": "New",
                "last_name": "Staff",
                "date_of_birth": "1988-01-01",
                "branch": str(self.branch.id),
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["branch_name"], self.branch.name)

    def test_staff_can_view_own_profile_not_list_all(self):
        _, profile = create_staff(branch=self.branch)
        self.client.force_authenticate(user=profile.user)

        own = self.client.get(f"/api/staff/{profile.id}/")
        self.assertEqual(own.status_code, 200)

        listing = self.client.get("/api/staff/")
        self.assertEqual(listing.status_code, 403)

    def test_staff_cannot_view_another_staff_profile(self):
        _, mine = create_staff(email="me@test.com", branch=self.branch)
        _, theirs = create_staff(email="them@test.com", branch=self.branch)
        self.client.force_authenticate(user=mine.user)
        response = self.client.get(f"/api/staff/{theirs.id}/")
        self.assertEqual(response.status_code, 404)
