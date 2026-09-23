from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from apps.shared.exceptions import DomainError

from .models import CustomerMembership, DiscountCode, MembershipPlan


class MembershipAlreadyActiveError(DomainError):
    status_code = 409
    code = "MEMBERSHIP_ALREADY_ACTIVE"
    default_message = "You already have an active membership. Cancel it before subscribing to a new plan."


class InvalidDiscountCodeError(DomainError):
    status_code = 400
    code = "INVALID_DISCOUNT_CODE"
    default_message = "This discount code is invalid, expired, or has been fully redeemed."


class MembershipService:
    @staticmethod
    @transaction.atomic
    def subscribe(customer_profile, plan_id):
        if CustomerMembership.objects.filter(
            customer=customer_profile, status=CustomerMembership.Status.ACTIVE, is_archived=False
        ).exists():
            raise MembershipAlreadyActiveError()
        plan = MembershipPlan.objects.get(id=plan_id, is_archived=False)
        return CustomerMembership.objects.create(customer=customer_profile, plan=plan)

    @staticmethod
    @transaction.atomic
    def cancel(membership):
        if membership.status != CustomerMembership.Status.ACTIVE:
            raise DomainError("Only an active membership can be cancelled.", code="MEMBERSHIP_NOT_ACTIVE")
        membership.status = CustomerMembership.Status.CANCELLED
        membership.cancelled_at = timezone.now()
        membership.ends_at = timezone.now()
        membership.save(update_fields=["status", "cancelled_at", "ends_at", "updated_at"])
        return membership

    @staticmethod
    def get_active_discount_percent(customer_profile) -> Decimal:
        """Used by RentalPricingService at checkout — returns 0 if no active membership."""
        membership = CustomerMembership.objects.filter(
            customer=customer_profile, status=CustomerMembership.Status.ACTIVE, is_archived=False
        ).select_related("plan").first()
        return membership.plan.rental_discount_percent if membership else Decimal("0")


class DiscountService:
    @staticmethod
    def validate_code(code: str) -> DiscountCode:
        try:
            discount = DiscountCode.objects.get(code__iexact=code)
        except DiscountCode.DoesNotExist:
            raise InvalidDiscountCodeError()
        if not discount.is_valid_now():
            raise InvalidDiscountCodeError()
        return discount

    @staticmethod
    @transaction.atomic
    def redeem(discount_code: DiscountCode):
        """Increments the redemption counter. Called once checkout succeeds."""
        DiscountCode.objects.filter(id=discount_code.id).update(times_redeemed=F("times_redeemed") + 1)
        return discount_code
