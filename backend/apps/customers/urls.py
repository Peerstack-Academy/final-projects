"""customers module API routes — implemented in Phase 5."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "customers"

router = DefaultRouter()
router.register("", views.CustomerProfileViewSet, basename="customer")

urlpatterns = router.urls
