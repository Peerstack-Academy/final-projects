import logging

from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger("movie_rental")


class DomainError(Exception):
    """
    Base class for business-rule violations (e.g. COPY_UNAVAILABLE,
    PERMISSION_DENIED). Services raise these; the exception handler below
    converts them into the standard API error envelope.
    """

    status_code = 400
    code = "DOMAIN_ERROR"
    default_message = "A business rule was violated."

    def __init__(self, message: str | None = None, code: str | None = None):
        self.message = message or self.default_message
        self.code = code or self.code
        super().__init__(self.message)


class PermissionDeniedError(DomainError):
    """Raised by service/view code (not a DRF permission class) when an authenticated user
    tries to act on a resource they don't own — e.g. paying for someone else's rental."""

    status_code = 403
    code = "PERMISSION_DENIED"
    default_message = "You do not have permission to perform this action."


def custom_exception_handler(exc, context):
    """
    Wraps every API error (DRF validation errors, DomainError, permission
    errors, etc.) into a single consistent JSON shape:

        {"success": false, "message": "...", "code": "..."}

    Never leaks stack traces or internal details to the client.
    """
    if isinstance(exc, DomainError):
        logger.warning("Domain error: %s (%s)", exc.message, exc.code)
        from rest_framework.response import Response

        return Response(
            {"success": False, "message": exc.message, "code": exc.code},
            status=exc.status_code,
        )

    response = drf_exception_handler(exc, context)
    if response is None:
        logger.error("Unhandled exception: %s", exc.__class__.__name__)
        return response

    code = getattr(exc, "default_code", "ERROR")
    message = response.data
    if isinstance(response.data, dict):
        # Flatten DRF's field-error dict into a single readable message
        # while still returning the code for programmatic handling.
        first_key = next(iter(response.data), None)
        if first_key:
            detail = response.data[first_key]
            message = detail[0] if isinstance(detail, list) else detail

    response.data = {"success": False, "message": str(message), "code": str(code).upper()}
    return response
