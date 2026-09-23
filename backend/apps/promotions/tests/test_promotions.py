from datetime import timedelta
from decimal import Decimal

from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.promotions.models import CustomerMembership, DiscountCode, MembershipPlan
from apps.shared.test_utils import create_admin, create_customer, create_movie, create_movie_copy, create_rental_price

TEST_CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


@override_settings(CACHES=TEST_CACHES)
class MembershipTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin()
        self.plan = MembershipPlan.objects.create(
            name="Gold", monthly_price=Decimal("9.99"), rental_discount_percent=Decimal("20.00")
        )
        _, self.customer_profile = create_customer()
        self.client.force_authenticate(user=self.customer_profile.user)

    def test_subscribe_and_view_membership(self):
        response = self.client.post("/api/memberships/", {"plan": str(self.plan.id)}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "ACTIVE")
        self.assertEqual(response.data["plan_name"], "Gold")

    def test_cannot_subscribe_twice(self):
        self.client.post("/api/memberships/", {"plan": str(self.plan.id)}, format="json")
        response = self.client.post("/api/memberships/", {"plan": str(self.plan.id)}, format="json")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "MEMBERSHIP_ALREADY_ACTIVE")

    def test_cancel_membership_allows_resubscribing(self):
        create_response = self.client.post("/api/memberships/", {"plan": str(self.plan.id)}, format="json")
        membership_id = create_response.data["id"]

        cancel_response = self.client.post(f"/api/memberships/{membership_id}/cancel/")
        self.assertEqual(cancel_response.status_code, 200)
        self.assertEqual(cancel_response.data["status"], "CANCELLED")

        resubscribe = self.client.post("/api/memberships/", {"plan": str(self.plan.id)}, format="json")
        self.assertEqual(resubscribe.status_code, 201)

    def test_membership_discount_applied_at_checkout(self):
        movie = create_movie()
        copy = create_movie_copy(movie=movie)
        create_rental_price(movie, copy.format, rental_price="10.00", deposit="0")

        self.client.post("/api/memberships/", {"plan": str(self.plan.id)}, format="json")

        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(movie.id)}]}, format="json")
        self.assertEqual(checkout.status_code, 201)
        # 20% off a $10.00 subtotal = $2.00 discount
        self.assertEqual(str(checkout.data["discount_amount"]), "2.00")
        self.assertEqual(str(checkout.data["total_amount"]), "8.00")


@override_settings(CACHES=TEST_CACHES)
class DiscountCodeTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin()
        self.movie = create_movie()
        self.copy = create_movie_copy(movie=self.movie)
        create_rental_price(self.movie, self.copy.format, rental_price="20.00", deposit="0")
        _, self.customer_profile = create_customer()
        self.client.force_authenticate(user=self.customer_profile.user)

    def test_percentage_discount_code_applied_at_checkout(self):
        DiscountCode.objects.create(
            code="SAVE10", discount_type=DiscountCode.DiscountType.PERCENTAGE, discount_value=Decimal("10")
        )
        response = self.client.post(
            "/api/rentals/", {"items": [{"movie": str(self.movie.id)}], "discount_code": "save10"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(str(response.data["discount_amount"]), "2.00")  # 10% of $20

    def test_fixed_amount_discount_code(self):
        DiscountCode.objects.create(
            code="FLAT5", discount_type=DiscountCode.DiscountType.FIXED_AMOUNT, discount_value=Decimal("5.00")
        )
        response = self.client.post(
            "/api/rentals/", {"items": [{"movie": str(self.movie.id)}], "discount_code": "FLAT5"}, format="json"
        )
        self.assertEqual(str(response.data["discount_amount"]), "5.00")

    def test_expired_code_rejected(self):
        DiscountCode.objects.create(
            code="EXPIRED", discount_type=DiscountCode.DiscountType.FIXED_AMOUNT, discount_value=Decimal("5.00"),
            valid_until=timezone.now() - timedelta(days=1),
        )
        response = self.client.post(
            "/api/rentals/", {"items": [{"movie": str(self.movie.id)}], "discount_code": "EXPIRED"}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["code"], "INVALID_DISCOUNT_CODE")

    def test_fully_redeemed_code_rejected(self):
        DiscountCode.objects.create(
            code="ONEUSE", discount_type=DiscountCode.DiscountType.FIXED_AMOUNT, discount_value=Decimal("5.00"),
            max_redemptions=1, times_redeemed=1,
        )
        response = self.client.post(
            "/api/rentals/", {"items": [{"movie": str(self.movie.id)}], "discount_code": "ONEUSE"}, format="json"
        )
        self.assertEqual(response.status_code, 400)

    def test_redemption_counter_increments_on_use(self):
        code = DiscountCode.objects.create(
            code="COUNT1", discount_type=DiscountCode.DiscountType.FIXED_AMOUNT, discount_value=Decimal("1.00")
        )
        self.client.post(
            "/api/rentals/", {"items": [{"movie": str(self.movie.id)}], "discount_code": "COUNT1"}, format="json"
        )
        code.refresh_from_db()
        self.assertEqual(code.times_redeemed, 1)

    def test_admin_only_can_create_discount_codes(self):
        response = self.client.post(
            "/api/discount-codes/",
            {"code": "NEW", "discount_type": "FIXED_AMOUNT", "discount_value": "1.00"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

        self.client.force_authenticate(user=self.admin)
        admin_response = self.client.post(
            "/api/discount-codes/",
            {"code": "NEW", "discount_type": "FIXED_AMOUNT", "discount_value": "1.00"},
            format="json",
        )
        self.assertEqual(admin_response.status_code, 201)
