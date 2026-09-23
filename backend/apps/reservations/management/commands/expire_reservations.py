from django.core.management.base import BaseCommand

from apps.reservations.services import ReservationService


class Command(BaseCommand):
    """
    Releases expired reservation holds back to available inventory.
    Meant to run on a schedule (cron / celery beat) every minute or so;
    also safe to run manually or on-demand.
    """

    help = "Expire reservations past their hold window and release the copies back to AVAILABLE."

    def handle(self, *args, **options):
        count = ReservationService.expire_stale_reservations()
        self.stdout.write(self.style.SUCCESS(f"Expired {count} stale reservation(s)."))
