from django.test import TestCase
from rest_framework.test import APIClient

from apps.shared.test_utils import create_admin, create_age_rating, create_customer, create_genre, create_movie


class GenreReferenceDataTests(TestCase):
    """Covers the archive-instead-of-delete + admin-only-write pattern shared by
    genres, formats, age ratings, and branches."""

    def setUp(self):
        self.client = APIClient()
        self.admin, _ = (create_admin(), None)

    def test_anonymous_can_read_genres(self):
        create_genre("Action")
        response = self.client.get("/api/genres/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_anonymous_cannot_create_genre(self):
        response = self.client.post("/api/genres/", {"name": "Action"}, format="json")
        self.assertEqual(response.status_code, 401)

    def test_customer_cannot_create_genre(self):
        _, profile = create_customer()
        self.client.force_authenticate(user=profile.user)
        response = self.client.post("/api/genres/", {"name": "Action"}, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "PERMISSION_DENIED")

    def test_admin_can_create_and_archive_genre(self):
        self.client.force_authenticate(user=self.admin)
        create_response = self.client.post("/api/genres/", {"name": "Horror"}, format="json")
        self.assertEqual(create_response.status_code, 201)
        genre_id = create_response.data["id"]

        archive_response = self.client.delete(f"/api/genres/{genre_id}/")
        self.assertEqual(archive_response.status_code, 204)

        detail = self.client.get(f"/api/genres/{genre_id}/")
        self.assertTrue(detail.data["is_archived"])

        reactivate = self.client.post(f"/api/genres/{genre_id}/reactivate/")
        self.assertEqual(reactivate.status_code, 200)
        self.assertFalse(reactivate.data["is_archived"])

    def test_duplicate_genre_name_rejected(self):
        self.client.force_authenticate(user=self.admin)
        self.client.post("/api/genres/", {"name": "Comedy"}, format="json")
        response = self.client.post("/api/genres/", {"name": "Comedy"}, format="json")
        self.assertEqual(response.status_code, 400)


class MovieCatalogTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin()
        self.genre = create_genre("Sci-Fi")
        self.age_rating = create_age_rating("PG-13")

    def test_public_only_sees_published_movies(self):
        create_movie(genre=self.genre, age_rating=self.age_rating, title="Published", status="PUBLISHED")
        create_movie(genre=self.genre, age_rating=self.age_rating, title="Draft", status="DRAFT")

        response = self.client.get("/api/movies/")
        titles = [m["title"] for m in response.data["results"]]
        self.assertIn("Published", titles)
        self.assertNotIn("Draft", titles)

    def test_admin_sees_draft_movies_too(self):
        create_movie(genre=self.genre, age_rating=self.age_rating, title="Draft", status="DRAFT")
        self.client.force_authenticate(user=self.admin)
        response = self.client.get("/api/movies/")
        titles = [m["title"] for m in response.data["results"]]
        self.assertIn("Draft", titles)

    def test_filter_by_genre(self):
        other_genre = create_genre("Drama")
        create_movie(genre=self.genre, age_rating=self.age_rating, title="SciFi Movie")
        create_movie(genre=other_genre, age_rating=self.age_rating, title="Drama Movie")

        response = self.client.get("/api/movies/", {"genre": "Sci-Fi"})
        titles = [m["title"] for m in response.data["results"]]
        self.assertEqual(titles, ["SciFi Movie"])

    def test_search_by_title(self):
        create_movie(genre=self.genre, age_rating=self.age_rating, title="Interstellar Journey")
        create_movie(genre=self.genre, age_rating=self.age_rating, title="Unrelated Title")

        response = self.client.get("/api/movies/", {"search": "Interstellar"})
        self.assertEqual(response.data["count"], 1)

    def test_create_movie_rejects_archived_genre(self):
        self.genre.archive()
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/movies/",
            {
                "title": "Should Fail",
                "release_year": 2023,
                "duration_minutes": 90,
                "genre_id": str(self.genre.id),
                "age_rating_id": str(self.age_rating.id),
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_create_movie_response_is_full_detail_not_raw_model(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/movies/",
            {
                "title": "New Movie",
                "release_year": 2023,
                "duration_minutes": 90,
                "genre_id": str(self.genre.id),
                "age_rating_id": str(self.age_rating.id),
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        # Nested genre object, not just an id -- confirms DTO shape, not raw model dump.
        self.assertEqual(response.data["genre"]["name"], "Sci-Fi")
