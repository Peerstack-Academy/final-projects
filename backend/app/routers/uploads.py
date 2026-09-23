from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, status

from app.config import settings
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.upload import UploadOut
from app.storage import upload_bytes, validate_upload

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("", response_model=UploadOut, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile,
    folder: str = Query(default="uploads", pattern=r"^[a-zA-Z0-9_-]{1,64}$"),
    current_user: User = Depends(get_current_user),
) -> UploadOut:
    try:
        # Validate the inexpensive metadata first, then stream with a hard
        # limit so a forged Content-Length cannot exhaust server memory.
        validate_upload(file.filename or "", 0, file.content_type)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=str(exc)) from exc

    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    chunks: list[bytes] = []
    size_bytes = 0
    while chunk := await file.read(1024 * 1024):
        size_bytes += len(chunk)
        if size_bytes > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_MB}MB",
            )
        chunks.append(chunk)

    data = b"".join(chunks)
    try:
        validate_upload(file.filename or "", len(data), file.content_type)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    url = upload_bytes(data, file.filename or "upload", folder=folder)
    return UploadOut(url=url)
