"""reviews module API routes — implemented in Phase 10."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "reviews"

router = DefaultRouter()
router.register("", views.MovieReviewViewSet, basename="review")

urlpatterns = router.urls
