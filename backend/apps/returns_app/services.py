"""
Return processing (spec section 14). Follows the exact 8-step sequence
the spec lays out: verify rental, verify item belongs to it, calculate
late days, calculate late fee (reusing Phase 7's centralized calculator —
spec section 15: "Do not calculate late fees separately in multiple
parts"), update rental status, update copy status, create ReturnRecord,
all inside one transaction so nothing is left half-applied.
"""
from django.db import transaction
from django.utils import timezone

from apps.inventory.models import MovieCopy
from apps.rentals.models import Rental, RentalItem
from apps.rentals.services import RentalPricingService
from apps.shared.exceptions import DomainError

from .models import ReturnRecord


class ReturnNotAllowedError(DomainError):
    status_code = 409
    code = "RETURN_NOT_ALLOWED"
    default_message = "This rental is not in a returnable state."


class CopyNotPartOfRentalError(DomainError):
    status_code = 400
    code = "COPY_NOT_PART_OF_RENTAL"
    default_message = "This movie copy is not an active item on this rental."


class ReturnService:
    @staticmethod
    @transaction.atomic
    def process_return(rental_id, movie_copy_id, condition, processed_by_user, notes=""):
        # 1. Verify rental is in a state that can accept a return.
        rental = Rental.objects.select_for_update().select_related("customer").get(id=rental_id)
        if rental.status not in (Rental.Status.RENTED, Rental.Status.OVERDUE):
            raise ReturnNotAllowedError()

        # Verify the copy is genuinely an active item on this rental.
        rental_item = (
            RentalItem.objects.select_for_update()
            .filter(rental=rental, movie_copy_id=movie_copy_id, is_archived=False)
            .first()
        )
        if rental_item is None:
            raise CopyNotPartOfRentalError()

        copy = MovieCopy.objects.select_for_update().get(id=movie_copy_id)

        # 3/4. Calculate late days and late fee via the same centralized
        # calculator Phase 7 built — never duplicated here.
        price = RentalPricingService.price_for_copy(copy)
        returned_at = timezone.now()
        late_fee, late_days = RentalPricingService.calculate_late_fee(price, rental.due_date, returned_at)

        # 5. Update rental: accumulate the late fee into the running totals,
        # and mark RETURNED once every item has a return record.
        rental.late_fee_amount += late_fee
        rental.total_amount += late_fee
        rental.save(update_fields=["late_fee_amount", "total_amount", "updated_at"])

        # 6. Update the copy's status based on the reported condition.
        # A GOOD return goes straight back to AVAILABLE — ready to rent
        # again immediately, rather than sitting in an intermediate state
        # that requires a separate manual restock step.
        if condition == ReturnRecord.Condition.GOOD:
            copy.status = MovieCopy.Status.AVAILABLE
        elif condition == ReturnRecord.Condition.DAMAGED:
            copy.status = MovieCopy.Status.DAMAGED
        else:  # LOST
            copy.status = MovieCopy.Status.LOST
        copy.save(update_fields=["status", "updated_at"])

        # This item is no longer part of an active rental — archive it so
        # the copy can be checked out again without tripping RentalItem's
        # "one active item per copy" constraint (same fix as Phase 7's
        # cancel-and-rebook bug).
        rental_item.archive()

        # 7. Create the permanent audit record.
        return_record = ReturnRecord.objects.create(
            rental=rental,
            movie_copy=copy,
            condition=condition,
            late_days=late_days,
            late_fee=late_fee,
            processed_by=processed_by_user,
            notes=notes,
        )

        # If every item on this rental now has a return record, the whole
        # rental is done.
        remaining_items = RentalItem.objects.filter(rental=rental, is_archived=False).count()
        if remaining_items == 0:
            rental.status = Rental.Status.RETURNED
            rental.returned_at = returned_at
            rental.save(update_fields=["status", "returned_at", "updated_at"])

        return return_record
