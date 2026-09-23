from django.db import transaction

from apps.shared.exceptions import DomainError
from apps.catalog.models import Product
from apps.orders.models import OrderItem
from .models import Review


class ReviewService:
    @staticmethod
    @transaction.atomic
    def submit_review(customer, product, rating: int, comment: str = "") -> Review:
        product_id = product
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise DomainError("Product not found.", code="not_found", http_status=404)

        purchased = OrderItem.objects.filter(
            order__customer=customer, variant__product=product,
            order__status__in=["DELIVERED", "CONFIRMED", "SHIPPED"],
        ).exists()
        if not purchased:
            raise DomainError("You can only review products you have purchased.")

        review, _ = Review.objects.update_or_create(
            product=product, customer=customer,
            defaults={"rating": rating, "comment": comment, "moderation_status": Review.ModerationStatus.PENDING},
        )
        return review

    @staticmethod
    def moderate(review: Review, status: str) -> Review:
        review.moderation_status = status
        review.save(update_fields=["moderation_status"])
        return review
