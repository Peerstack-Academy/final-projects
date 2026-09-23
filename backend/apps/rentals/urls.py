"""rentals module API routes — implemented in Phase 7."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "rentals"

router = DefaultRouter()
router.register("", views.RentalViewSet, basename="rental")

urlpatterns = router.urls
