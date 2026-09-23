import logging
import time

logger = logging.getLogger("movie_rental")

# Fields that must never be written to logs, even accidentally.
SENSITIVE_KEYS = {"password", "token", "access", "refresh", "card_number", "cvv", "authorization"}


class RequestLoggingMiddleware:
    """
    Logs method/path/status/duration for every request. Deliberately does
    NOT log request bodies or headers, so credentials, tokens and card data
    can never leak into application logs (spec section 34).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()
        response = self.get_response(request)
        duration_ms = (time.monotonic() - start) * 1000
        logger.info(
            "%s %s -> %s (%.1fms)",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
        )
        return response
