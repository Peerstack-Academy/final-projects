"""reservations module API routes — implemented in Phase 6."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "reservations"

router = DefaultRouter()
router.register("", views.ReservationViewSet, basename="reservation")

urlpatterns = router.urls
