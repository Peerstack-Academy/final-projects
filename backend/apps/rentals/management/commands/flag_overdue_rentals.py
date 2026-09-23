from django.core.management.base import BaseCommand

from apps.rentals.services import RentalService


class Command(BaseCommand):
    help = "Flip RENTED rentals past their due date to OVERDUE. Meant to run on a schedule."

    def handle(self, *args, **options):
        count = RentalService.flag_overdue_rentals()
        self.stdout.write(self.style.SUCCESS(f"Flagged {count} rental(s) as overdue."))
