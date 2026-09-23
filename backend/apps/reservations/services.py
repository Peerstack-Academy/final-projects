"""
Reservation service — creates/cancels time-limited holds and prevents
expired reservations from blocking inventory indefinitely (spec section
12: "Prevent expired reservations from blocking inventory indefinitely").

PostgreSQL rows are authoritative. Redis only mirrors the currently-active
hold (keyed by copy id) with a TTL matching the reservation's expiry, as a
fast cache for "is this copy currently held" lookups — it is never
consulted as the source of truth (spec section 22).
"""
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.utils import timezone

from apps.inventory.models import MovieCopy
from apps.inventory.services import AvailabilityService
from apps.shared.exceptions import DomainError

from .models import Reservation


def _hold_cache_key(copy_id):
    return f"reservation:hold:{copy_id}"


class ReservationNotActiveError(DomainError):
    status_code = 409
    code = "RESERVATION_NOT_ACTIVE"
    default_message = "Only active reservations can be modified."


class ReservationService:
    @staticmethod
    @transaction.atomic
    def create_reservation(customer_profile, movie_id, format_id=None):
        """
        Locks and holds one available copy for the configured hold window.
        Runs inside a single transaction so the copy-status flip and the
        Reservation row are created atomically — if anything fails, the
        copy is never left dangling as RESERVED with no reservation.
        """
        copy = AvailabilityService.get_available_copy_for_update(movie_id, format_id)
        copy.status = MovieCopy.Status.RESERVED
        copy.save(update_fields=["status", "updated_at"])

        hold_minutes = getattr(settings, "RESERVATION_HOLD_MINUTES", 15)
        expires_at = timezone.now() + timedelta(minutes=hold_minutes)

        reservation = Reservation.objects.create(
            customer=customer_profile,
            movie_id=movie_id,
            movie_copy=copy,
            expires_at=expires_at,
        )
        cache.set(_hold_cache_key(copy.id), str(reservation.id), timeout=hold_minutes * 60)
        return reservation

    @staticmethod
    @transaction.atomic
    def cancel_reservation(reservation_id):
        reservation = Reservation.objects.select_for_update().select_related("movie_copy").get(id=reservation_id)
        if reservation.status != Reservation.Status.ACTIVE:
            raise ReservationNotActiveError("Only active reservations can be cancelled.")

        reservation.status = Reservation.Status.CANCELLED
        reservation.save(update_fields=["status", "updated_at"])

        copy = reservation.movie_copy
        if copy.status == MovieCopy.Status.RESERVED:
            copy.status = MovieCopy.Status.AVAILABLE
            copy.save(update_fields=["status", "updated_at"])

        cache.delete(_hold_cache_key(copy.id))
        return reservation

    @staticmethod
    def expire_stale_reservations():
        """
        Releases any ACTIVE reservation past its expires_at back to
        AVAILABLE inventory. Intended to run both from a periodic
        management command (see management/commands/expire_reservations.py)
        and lazily before read operations, so state is correct even
        without a scheduler wired up yet.
        """
        expired_count = 0
        stale_ids = list(
            Reservation.objects.filter(
                status=Reservation.Status.ACTIVE, expires_at__lt=timezone.now()
            ).values_list("id", flat=True)
        )
        for reservation_id in stale_ids:
            with transaction.atomic():
                reservation = (
                    Reservation.objects.select_for_update()
                    .select_related("movie_copy")
                    .filter(id=reservation_id, status=Reservation.Status.ACTIVE)
                    .first()
                )
                if reservation is None:
                    continue  # already handled concurrently
                reservation.status = Reservation.Status.EXPIRED
                reservation.save(update_fields=["status", "updated_at"])

                copy = reservation.movie_copy
                if copy.status == MovieCopy.Status.RESERVED:
                    copy.status = MovieCopy.Status.AVAILABLE
                    copy.save(update_fields=["status", "updated_at"])

                cache.delete(_hold_cache_key(copy.id))
                expired_count += 1
        return expired_count
