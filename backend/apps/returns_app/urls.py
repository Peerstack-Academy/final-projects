"""returns module API routes — implemented in Phase 9."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "returns"

router = DefaultRouter()
router.register("", views.ReturnRecordViewSet, basename="return")

urlpatterns = router.urls
