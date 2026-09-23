from django.test import TestCase
from rest_framework.test import APIClient

from apps.shared.test_utils import create_admin, create_customer, create_movie


class MovieReviewTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.movie = create_movie()
        _, self.customer_profile = create_customer()
        self.client.force_authenticate(user=self.customer_profile.user)

    def test_create_review_recalculates_movie_rating(self):
        response = self.client.post(
            "/api/reviews/", {"movie": str(self.movie.id), "rating": 8, "comment": "Great"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.movie.refresh_from_db()
        self.assertEqual(str(self.movie.rating), "8.0")

    def test_duplicate_review_rejected(self):
        self.client.post("/api/reviews/", {"movie": str(self.movie.id), "rating": 8}, format="json")
        response = self.client.post("/api/reviews/", {"movie": str(self.movie.id), "rating": 5}, format="json")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "DUPLICATE_REVIEW")

    def test_invalid_rating_rejected(self):
        response = self.client.post("/api/reviews/", {"movie": str(self.movie.id), "rating": 15}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_average_rating_across_multiple_reviews(self):
        self.client.post("/api/reviews/", {"movie": str(self.movie.id), "rating": 8}, format="json")
        _, other_profile = create_customer(email="other@test.com")
        self.client.force_authenticate(user=other_profile.user)
        self.client.post("/api/reviews/", {"movie": str(self.movie.id), "rating": 4}, format="json")

        self.movie.refresh_from_db()
        self.assertEqual(str(self.movie.rating), "6.0")

    def test_owner_can_edit_own_review_not_others(self):
        create_response = self.client.post("/api/reviews/", {"movie": str(self.movie.id), "rating": 8}, format="json")
        review_id = create_response.data["id"]

        _, other_profile = create_customer(email="other@test.com")
        self.client.force_authenticate(user=other_profile.user)
        other_edit = self.client.patch(f"/api/reviews/{review_id}/", {"rating": 1}, format="json")
        self.assertEqual(other_edit.status_code, 403)

        self.client.force_authenticate(user=self.customer_profile.user)
        own_edit = self.client.patch(f"/api/reviews/{review_id}/", {"rating": 10}, format="json")
        self.assertEqual(own_edit.status_code, 200)
        self.movie.refresh_from_db()
        self.assertEqual(str(self.movie.rating), "10.0")

    def test_admin_moderation_hides_review_and_recalculates(self):
        create_response = self.client.post("/api/reviews/", {"movie": str(self.movie.id), "rating": 8}, format="json")
        review_id = create_response.data["id"]

        admin = create_admin()
        self.client.force_authenticate(user=admin)
        moderate_response = self.client.post(f"/api/reviews/{review_id}/moderate/", {"is_flagged": True}, format="json")
        self.assertEqual(moderate_response.status_code, 200)

        self.movie.refresh_from_db()
        self.assertEqual(str(self.movie.rating), "0.0")

        public_list = APIClient().get("/api/reviews/", {"movie": str(self.movie.id)})
        self.assertEqual(public_list.data["count"], 0)

    def test_customer_cannot_moderate(self):
        create_response = self.client.post("/api/reviews/", {"movie": str(self.movie.id), "rating": 8}, format="json")
        response = self.client.post(
            f"/api/reviews/{create_response.data['id']}/moderate/", {"is_flagged": True}, format="json"
        )
        self.assertIn(response.status_code, (403, 404))


class WishlistTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.movie = create_movie()
        _, self.customer_profile = create_customer()
        self.client.force_authenticate(user=self.customer_profile.user)

    def test_add_and_list_wishlist(self):
        response = self.client.post("/api/wishlist/", {"movie": str(self.movie.id)}, format="json")
        self.assertEqual(response.status_code, 201)

        listing = self.client.get("/api/wishlist/")
        self.assertEqual(listing.data["count"], 1)

    def test_duplicate_wishlist_entry_rejected(self):
        self.client.post("/api/wishlist/", {"movie": str(self.movie.id)}, format="json")
        response = self.client.post("/api/wishlist/", {"movie": str(self.movie.id)}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_wishlist_is_private_per_customer(self):
        self.client.post("/api/wishlist/", {"movie": str(self.movie.id)}, format="json")
        _, other_profile = create_customer(email="other@test.com")
        self.client.force_authenticate(user=other_profile.user)
        response = self.client.get("/api/wishlist/")
        self.assertEqual(response.data["count"], 0)

    def test_remove_and_readd(self):
        create_response = self.client.post("/api/wishlist/", {"movie": str(self.movie.id)}, format="json")
        entry_id = create_response.data["id"]

        delete_response = self.client.delete(f"/api/wishlist/{entry_id}/")
        self.assertEqual(delete_response.status_code, 204)

        readd_response = self.client.post("/api/wishlist/", {"movie": str(self.movie.id)}, format="json")
        self.assertEqual(readd_response.status_code, 201)
