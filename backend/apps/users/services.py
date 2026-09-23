from apps.shared.exceptions import DomainError
from .models import User


class UserService:
    @staticmethod
    def set_account_status(user_id: str, new_status: str) -> User:
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise DomainError("User not found.", code="not_found", http_status=404)
        user.account_status = new_status
        user.is_active = new_status == User.Status.ACTIVE
        user.save(update_fields=["account_status", "is_active"])
        return user
