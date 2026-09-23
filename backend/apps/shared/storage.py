"""
Media storage abstraction (spec section 2 "Storage" / section 27).

Business/domain code should never import Django's storage backends
directly. Instead, model fields use `get_media_storage()` so switching
between local disk and S3-compatible storage is a single config change
(STORAGE_BACKEND=local|s3 in .env), not a code change.
"""
from django.conf import settings
from django.core.files.storage import FileSystemStorage


def get_media_storage():
    if settings.STORAGE_BACKEND == "s3":
        from storages.backends.s3boto3 import S3Boto3Storage

        return S3Boto3Storage()
    return FileSystemStorage(location=settings.MEDIA_ROOT, base_url=settings.MEDIA_URL)
