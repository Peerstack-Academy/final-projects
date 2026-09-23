"""inventory module API routes. Branches implemented in Phase 3; movie-copies/pricing in Phase 4."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "inventory"

router = DefaultRouter()
router.register("movie-copies", views.MovieCopyViewSet, basename="movie-copy")
router.register("rental-prices", views.RentalPriceViewSet, basename="rental-price")
router.register("branches", views.BranchViewSet, basename="branch")

urlpatterns = router.urls
