"""wishlist API routes — separate top-level prefix per spec section 18 (/api/wishlist/)."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "wishlist"

router = DefaultRouter()
router.register("", views.WishlistViewSet, basename="wishlist")

urlpatterns = router.urls
