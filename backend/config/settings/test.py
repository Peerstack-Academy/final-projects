"""
Settings used by `python manage.py test` (and CI). Swaps PostgreSQL for
SQLite and Redis for Django's in-memory cache so the full test suite runs
fast and dependency-free, without requiring `docker compose up` first.

Production and local development still run against real PostgreSQL/Redis
(see development.py / production.py) — this file exists only to make the
automated test suite (Phase 12) self-contained.
"""
from .base import *  # noqa: F401,F403

DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}

# In-memory channel layer for the test suite -- no live Redis required.
# Production/dev use the real Redis-backed layer from base.py.
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    }
}

# PASSWORD_HASHERS deliberately NOT overridden here (kept as bcrypt from
# base.py) — apps/auth_app/tests asserts the real hasher produces a
# bcrypt_sha256$ prefix, so swapping to a faster test-only hasher would
# make that test meaningless.

# Quiet the request/domain-error logging during test runs so `manage.py
# test` output stays readable — the log statements themselves are still
# exercised (and covered), just not printed to the console.
LOGGING["root"]["level"] = "CRITICAL"  # noqa: F405
LOGGING["loggers"]["django"]["level"] = "CRITICAL"  # noqa: F405
LOGGING["loggers"]["movie_rental"]["level"] = "CRITICAL"  # noqa: F405
