"""
Rental business logic, centralized per spec section 10/11: "Rental totals
must be calculated centrally" and "Do not duplicate rental calculation
logic across multiple views." Every total (subtotal, deposit, discount,
tax, final total) is computed exactly once, here.
"""
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.inventory.models import MovieCopy, RentalPrice
from apps.inventory.services import AvailabilityService
from apps.reservations.models import Reservation
from apps.shared.exceptions import DomainError, PermissionDeniedError

from .models import Rental, RentalItem


class PriceNotConfiguredError(DomainError):
    status_code = 409
    code = "PRICE_NOT_CONFIGURED"
    default_message = "No active rental price is configured for this movie/format."


class RentalNotModifiableError(DomainError):
    status_code = 409
    code = "RENTAL_NOT_MODIFIABLE"
    default_message = "This rental can no longer be modified."


class RentalPricingService:
    """The single place that turns a MovieCopy into a priced line item."""

    @staticmethod
    def price_for_copy(movie_copy):
        price = RentalPrice.objects.filter(
            movie_id=movie_copy.movie_id, format_id=movie_copy.format_id, is_current=True, is_archived=False
        ).first()
        if price is None:
            raise PriceNotConfiguredError()
        return price

    @staticmethod
    def calculate_late_fee(price, due_date, returned_at=None):
        """
        Centralized late-fee calculation reused by both rental status
        checks and the Returns module (Phase 9), per spec section 15:
        "Do not calculate late fees separately in multiple parts."
        """
        returned_at = returned_at or timezone.now()
        if due_date is None or returned_at <= due_date:
            return Decimal("0"), 0
        late_days = (returned_at.date() - due_date.date()).days
        late_days = max(late_days, 0)
        return (price.daily_late_fee * late_days), late_days


class RentalService:
    @staticmethod
    @transaction.atomic
    def checkout(customer_profile, items, discount_code=None):
        """
        items: list of dicts, each either
            {"reservation_id": <uuid>}                    — fulfil an existing hold
            {"movie_id": <uuid>, "format_id": <uuid|None>} — lock a fresh copy
        discount_code: optional promo code string (apps.promotions.models.DiscountCode)

        Creates one Rental (status=PENDING_PAYMENT) covering all items in a
        single checkout session, with every copy locked/held so nothing can
        be double-booked while payment is pending (Phase 8 will flip the
        rental to RENTED on confirmed payment). Discounts are computed from
        two independent sources — an active membership's flat percentage
        (apps.promotions.services.MembershipService) and an optional
        one-off promo code (apps.promotions.services.DiscountService) — and
        summed into a single discount_amount, never duplicated elsewhere.
        """
        if not items:
            raise DomainError("A rental must include at least one item.", code="EMPTY_CHECKOUT")

        rental = Rental.objects.create(customer=customer_profile, status=Rental.Status.PENDING_PAYMENT)

        subtotal = Decimal("0")
        deposit_total = Decimal("0")
        max_duration = 1

        for item in items:
            if item.get("reservation_id"):
                reservation = (
                    Reservation.objects.select_for_update()
                    .select_related("movie_copy")
                    .get(id=item["reservation_id"])
                )
                if reservation.status != Reservation.Status.ACTIVE:
                    raise DomainError("Reservation is not active.", code="RESERVATION_NOT_ACTIVE")
                if reservation.customer_id != customer_profile.id:
                    raise PermissionDeniedError("This reservation does not belong to you.")
                copy = reservation.movie_copy
                reservation.status = Reservation.Status.FULFILLED
                reservation.save(update_fields=["status", "updated_at"])
            else:
                copy = AvailabilityService.get_available_copy_for_update(item["movie_id"], item.get("format_id"))
                copy.status = MovieCopy.Status.RESERVED  # held pending payment, same as a reservation hold
                copy.save(update_fields=["status", "updated_at"])

            price = RentalPricingService.price_for_copy(copy)
            RentalItem.objects.create(
                rental=rental, movie_copy=copy, unit_price=price.rental_price, deposit=price.deposit_amount
            )
            subtotal += price.rental_price
            deposit_total += price.deposit_amount
            max_duration = max(max_duration, price.rental_duration_days)

        discount_total = RentalService._calculate_discount(customer_profile, subtotal, discount_code)

        tax_rate = Decimal(str(getattr(settings, "RENTAL_TAX_RATE", "0")))
        tax_amount = ((subtotal - discount_total) * tax_rate).quantize(Decimal("0.01"))
        total = subtotal + deposit_total + tax_amount - discount_total

        rental.subtotal = subtotal
        rental.deposit_amount = deposit_total
        rental.discount_amount = discount_total
        rental.tax_amount = tax_amount
        rental.total_amount = total
        rental.rental_duration_days = max_duration
        rental.save()
        return rental

    @staticmethod
    def _calculate_discount(customer_profile, subtotal, discount_code):
        """
        Sums an active membership's percentage discount with an optional
        one-off promo code's discount, both computed against the pre-discount
        subtotal (not stacked multiplicatively) — a simple, predictable rule
        that's easy for a customer to verify on their own receipt.
        """
        from apps.promotions.services import DiscountService, MembershipService

        total_discount = Decimal("0")

        membership_percent = MembershipService.get_active_discount_percent(customer_profile)
        if membership_percent:
            total_discount += (subtotal * membership_percent / Decimal("100")).quantize(Decimal("0.01"))

        if discount_code:
            code = DiscountService.validate_code(discount_code)
            total_discount += code.calculate_discount(subtotal)
            DiscountService.redeem(code)

        return min(total_discount, subtotal)  # never discount below zero

    @staticmethod
    @transaction.atomic
    def mark_rented(rental_id):
        """
        Transitions PENDING_PAYMENT -> RENTED, flips every item's copy to
        RENTED, and sets the due date. Called by the Payments module
        (Phase 8) once a payment is confirmed — never exposed directly as
        a public "just mark it rented" endpoint, since payment confirmation
        is what's supposed to trigger this (spec section 13).
        """
        rental = Rental.objects.select_for_update().select_related("customer").get(id=rental_id)
        if rental.status != Rental.Status.PENDING_PAYMENT:
            raise RentalNotModifiableError("Only a pending-payment rental can be confirmed as rented.")

        now = timezone.now()
        rental.status = Rental.Status.RENTED
        rental.rented_at = now
        rental.due_date = now + timedelta(days=rental.rental_duration_days)
        rental.save(update_fields=["status", "rented_at", "due_date", "updated_at"])

        copy_ids = list(rental.items.filter(is_archived=False).values_list("movie_copy_id", flat=True))
        MovieCopy.objects.filter(id__in=copy_ids).update(status=MovieCopy.Status.RENTED)
        return rental

    @staticmethod
    @transaction.atomic
    def cancel(rental_id):
        """
        Only a PENDING_PAYMENT rental can be cancelled directly (an already
        RENTED rental requires a return/refund flow instead — Phase 9).
        Releases every held copy back to AVAILABLE.
        """
        rental = Rental.objects.select_for_update().get(id=rental_id)
        if rental.status != Rental.Status.PENDING_PAYMENT:
            raise RentalNotModifiableError("Only a pending-payment rental can be cancelled directly.")

        rental.status = Rental.Status.CANCELLED
        rental.save(update_fields=["status", "updated_at"])

        items = list(rental.items.filter(is_archived=False))
        copy_ids = [i.movie_copy_id for i in items]
        for rental_item in items:
            rental_item.archive()  # unique constraint only applies to active items — see RentalItem.Meta
        MovieCopy.objects.filter(id__in=copy_ids, status=MovieCopy.Status.RESERVED).update(
            status=MovieCopy.Status.AVAILABLE
        )
        return rental

    @staticmethod
    def flag_overdue_rentals():
        """
        Flips RENTED rentals past their due_date to OVERDUE. Like
        reservation expiry (Phase 6), meant to run on a schedule and is
        also safe to call on-demand / lazily before reads.
        """
        now = timezone.now()
        return Rental.objects.filter(status=Rental.Status.RENTED, due_date__lt=now).update(status=Rental.Status.OVERDUE)
