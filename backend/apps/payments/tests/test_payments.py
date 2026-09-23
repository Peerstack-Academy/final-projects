import hashlib
import hmac
import json
import time

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.payments.models import Payment
from apps.payments.providers import ChargeResult, PaymentProvider
from apps.payments.services import PaymentService
from apps.shared.test_utils import create_customer, create_movie, create_movie_copy, create_rental_price

TEST_CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


class FakeSucceedingProvider(PaymentProvider):
    name = "stripe"

    def charge(self, amount, currency, payment_method_token):
        return ChargeResult(success=True, reference="pi_fake_success")

    def refund(self, provider_reference, amount):
        from apps.payments.providers import RefundResult

        return RefundResult(success=True, reference="re_fake")


class FakeFailingProvider(PaymentProvider):
    name = "stripe"

    def charge(self, amount, currency, payment_method_token):
        return ChargeResult(success=False, reference=None, failure_reason="Card declined.")


@override_settings(CACHES=TEST_CACHES, STRIPE_SECRET_KEY="", STRIPE_WEBHOOK_SECRET="whsec_test")
class PaymentFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.movie = create_movie()
        self.copy = create_movie_copy(movie=self.movie)
        create_rental_price(self.movie, self.copy.format, rental_price="5.00", deposit="0")
        _, self.customer_profile = create_customer()
        self.client.force_authenticate(user=self.customer_profile.user)

        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(self.movie.id)}]}, format="json")
        self.rental_id = checkout.data["id"]
        self.addCleanup(lambda: PaymentService.PROVIDER_REGISTRY.__setitem__(
            Payment.Provider.STRIPE, __import__("apps.payments.providers", fromlist=["StripePaymentProvider"]).StripePaymentProvider
        ))

    def test_unconfigured_provider_fails_cleanly_never_fake_success(self):
        response = self.client.post(
            "/api/payments/", {"rental": self.rental_id, "provider": "STRIPE", "payment_method_token": "pm_x"}, format="json"
        )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["code"], "PAYMENT_PROVIDER_NOT_CONFIGURED")

    def test_successful_charge_marks_rental_rented(self):
        PaymentService.PROVIDER_REGISTRY[Payment.Provider.STRIPE] = FakeSucceedingProvider
        response = self.client.post(
            "/api/payments/", {"rental": self.rental_id, "provider": "STRIPE", "payment_method_token": "pm_x"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "SUCCEEDED")

        rental_response = self.client.get(f"/api/rentals/{self.rental_id}/")
        self.assertEqual(rental_response.data["status"], "RENTED")
        self.assertIsNotNone(rental_response.data["due_date"])

    def test_failed_charge_keeps_rental_pending(self):
        PaymentService.PROVIDER_REGISTRY[Payment.Provider.STRIPE] = FakeFailingProvider
        response = self.client.post(
            "/api/payments/", {"rental": self.rental_id, "provider": "STRIPE", "payment_method_token": "pm_x"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "FAILED")

        rental_response = self.client.get(f"/api/rentals/{self.rental_id}/")
        self.assertEqual(rental_response.data["status"], "PENDING_PAYMENT")

    def test_customer_cannot_pay_for_another_customers_rental(self):
        _, other_profile = create_customer(email="other@test.com")
        self.client.force_authenticate(user=other_profile.user)
        response = self.client.post(
            "/api/payments/", {"rental": self.rental_id, "provider": "STRIPE", "payment_method_token": "pm_x"}, format="json"
        )
        self.assertEqual(response.status_code, 403)

    def test_admin_refund_flips_statuses(self):
        from apps.shared.test_utils import create_admin

        PaymentService.PROVIDER_REGISTRY[Payment.Provider.STRIPE] = FakeSucceedingProvider
        pay_response = self.client.post(
            "/api/payments/", {"rental": self.rental_id, "provider": "STRIPE", "payment_method_token": "pm_x"}, format="json"
        )
        payment_id = pay_response.data["id"]

        admin = create_admin()
        self.client.force_authenticate(user=admin)
        refund_response = self.client.post(f"/api/payments/{payment_id}/refund/")
        self.assertEqual(refund_response.status_code, 200)
        self.assertEqual(refund_response.data["status"], "REFUNDED")

        rental_response = self.client.get(f"/api/rentals/{self.rental_id}/")
        self.assertEqual(rental_response.data["status"], "REFUNDED")

    def test_customer_cannot_refund(self):
        PaymentService.PROVIDER_REGISTRY[Payment.Provider.STRIPE] = FakeSucceedingProvider
        pay_response = self.client.post(
            "/api/payments/", {"rental": self.rental_id, "provider": "STRIPE", "payment_method_token": "pm_x"}, format="json"
        )
        response = self.client.post(f"/api/payments/{pay_response.data['id']}/refund/")
        self.assertEqual(response.status_code, 403)


@override_settings(CACHES=TEST_CACHES, STRIPE_WEBHOOK_SECRET="whsec_test")
class StripeWebhookTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        movie = create_movie()
        copy = create_movie_copy(movie=movie)
        create_rental_price(movie, copy.format)
        _, customer_profile = create_customer()
        self.client.force_authenticate(user=customer_profile.user)
        checkout = self.client.post("/api/rentals/", {"items": [{"movie": str(movie.id)}]}, format="json")
        self.rental_id = checkout.data["id"]

        self.payment = Payment.objects.create(
            rental_id=self.rental_id, provider=Payment.Provider.STRIPE, amount=5,
            provider_reference="pi_webhook_test", status=Payment.Status.PENDING,
        )

    def _signed_request(self, payload: dict, secret="whsec_test"):
        body = json.dumps(payload).encode()
        timestamp = int(time.time())
        signed_payload = f"{timestamp}.".encode() + body
        signature = hmac.new(secret.encode(), signed_payload, hashlib.sha256).hexdigest()
        return body, f"t={timestamp},v1={signature}"

    def test_valid_signature_marks_payment_succeeded(self):
        body, header = self._signed_request({
            "id": "evt_1", "type": "payment_intent.succeeded",
            "data": {"object": {"id": "pi_webhook_test", "status": "succeeded"}},
        })
        response = self.client.post(
            "/api/payments/webhooks/stripe/", data=body, content_type="application/json", HTTP_STRIPE_SIGNATURE=header
        )
        self.assertEqual(response.status_code, 200)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.SUCCEEDED)

    def test_invalid_signature_rejected(self):
        body, _ = self._signed_request({
            "id": "evt_1", "type": "payment_intent.succeeded",
            "data": {"object": {"id": "pi_webhook_test", "status": "succeeded"}},
        })
        response = self.client.post(
            "/api/payments/webhooks/stripe/", data=body, content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=123,v1=deadbeef",
        )
        self.assertEqual(response.status_code, 400)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.PENDING)
