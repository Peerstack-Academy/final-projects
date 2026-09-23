"""catalog module API routes. Genres/formats/age-ratings implemented in Phase 3; movies in Phase 4."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "catalog"

router = DefaultRouter()
router.register("movies", views.MovieViewSet, basename="movie")
router.register("genres", views.GenreViewSet, basename="genre")
router.register("movie-formats", views.MovieFormatViewSet, basename="movie-format")
router.register("age-ratings", views.AgeRatingViewSet, basename="age-rating")

urlpatterns = router.urls
