"""promotions module API routes: membership plans, customer memberships, discount codes."""
from rest_framework.routers import DefaultRouter

from . import views

app_name = "promotions"

router = DefaultRouter()
router.register("membership-plans", views.MembershipPlanViewSet, basename="membership-plan")
router.register("memberships", views.CustomerMembershipViewSet, basename="membership")
router.register("discount-codes", views.DiscountCodeViewSet, basename="discount-code")

urlpatterns = router.urls
