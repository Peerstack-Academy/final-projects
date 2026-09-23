from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.users.models import User


class IsAdminOrReadOnly(BasePermission):
    """
    Anyone (including anonymous visitors browsing the public catalog) can
    read. Only Admin can create/update/archive. Used for reference/lookup
    data managed centrally by admins: genres, formats, age ratings,
    branches (spec section 4.1).
    """

    message = "Admin access required to modify this resource."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.ADMIN)


class IsAdmin(BasePermission):
    message = "Admin access required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.ADMIN)


class IsStaffRole(BasePermission):
    message = "Staff access required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.STAFF)


class IsCustomer(BasePermission):
    message = "Customer access required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.CUSTOMER)


class IsAdminOrStaff(BasePermission):
    message = "Admin or staff access required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in {User.Role.ADMIN, User.Role.STAFF}
        )


class IsOwner(BasePermission):
    """
    Object-level check: the object must expose a `.user` (or `.customer.user`)
    attribute matching the requester, or the requester must be an Admin.
    Used so a customer can never reach another customer's private resources
    (spec section 5 / 20).
    """

    message = "You do not have permission to access this resource."

    def has_object_permission(self, request, view, obj):
        if request.user.role == User.Role.ADMIN:
            return True
        owner_user = getattr(obj, "user", None)
        if owner_user is None:
            customer = getattr(obj, "customer", None)
            owner_user = getattr(customer, "user", None)
        return owner_user == request.user


class IsBranchScopedStaff(BasePermission):
    """
    Object-level check: staff may only act on resources tied to their own
    branch (spec section 5: "A staff member MUST NOT access rentals outside
    their authorized branch or permission scope"). Admins bypass this check.
    """

    message = "This resource is outside your branch's permission scope."

    def has_object_permission(self, request, view, obj):
        if request.user.role == User.Role.ADMIN:
            return True
        if request.user.role != User.Role.STAFF:
            return False
        staff_profile = getattr(request.user, "staff_profile", None)
        obj_branch = getattr(obj, "branch", None)
        if obj_branch is None:
            movie_copy = getattr(obj, "movie_copy", None)
            obj_branch = getattr(movie_copy, "branch", None)
        return staff_profile is not None and obj_branch is not None and staff_profile.branch_id == obj_branch.id
