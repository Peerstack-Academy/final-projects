"""staff module API routes — implemented in Phase 5."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "staff"

router = DefaultRouter()
router.register("", views.StaffProfileViewSet, basename="staff")

urlpatterns = router.urls
