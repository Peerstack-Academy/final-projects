"""
Availability service — the single place that decides which MovieCopy a
customer can rent, and locks it against concurrent checkout attempts
(spec section 9/32: "Only one rental should succeed").
"""
from django.db import transaction

from apps.shared.exceptions import DomainError

from .models import MovieCopy


class CopyUnavailableError(DomainError):
    status_code = 409
    code = "COPY_UNAVAILABLE"
    default_message = "Movie copy is currently unavailable."


class AvailabilityService:
    @staticmethod
    def get_available_copy_for_update(movie_id, format_id=None):
        """
        Selects one AVAILABLE copy for a movie (optionally restricted to a
        format) and row-locks it with SELECT ... FOR UPDATE so a second,
        concurrent request cannot select the same row until this
        transaction commits or rolls back. Must be called inside
        transaction.atomic() by the caller (reservations/rentals modules).
        """
        assert transaction.get_connection().in_atomic_block, (
            "get_available_copy_for_update must run inside transaction.atomic()"
        )
        queryset = MovieCopy.objects.select_for_update(skip_locked=True).filter(
            movie_id=movie_id, status=MovieCopy.Status.AVAILABLE, is_active=True, is_archived=False
        )
        if format_id:
            queryset = queryset.filter(format_id=format_id)

        copy = queryset.first()
        if copy is None:
            raise CopyUnavailableError()
        return copy

    @staticmethod
    def count_available(movie_id):
        return MovieCopy.objects.filter(
            movie_id=movie_id, status=MovieCopy.Status.AVAILABLE, is_active=True, is_archived=False
        ).count()
