import base64
import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, UploadFile
from sqlmodel import Session

from src.domain.models import ALLOWED_IMAGE_MIME_TYPES, MAX_IMAGE_SIZE, NoteImage
from src.repositories.notes.get_note_by_id_repository import get_note_by_id_repository
from src.repositories.notes.images.create_image_repository import (
    create_image_repository,
)


def upload_image_service(
    session: Session,
    note_id: str,
    user_id: str,
    file: UploadFile,
) -> NoteImage:
    # Verify note exists and belongs to user
    note = get_note_by_id_repository(session, note_id)
    if note is None or note.user_id != user_id:
        raise HTTPException(status_code=404, detail="Note not found")

    # Validate content type
    if file.content_type not in ALLOWED_IMAGE_MIME_TYPES:
        allowed = ", ".join(sorted(ALLOWED_IMAGE_MIME_TYPES))
        raise HTTPException(
            status_code=400,
            detail=f"Invalid image type. Allowed: {allowed}",
        )

    # Read file content
    content = file.file.read(MAX_IMAGE_SIZE + 1)
    if len(content) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {MAX_IMAGE_SIZE // (1024 * 1024)}MB",
        )

    if content.startswith(b"\xff\xd8\xff"):
        detected_mime = "image/jpeg"
    elif content.startswith(b"\x89PNG\r\n\x1a\n"):
        detected_mime = "image/png"
    elif content.startswith((b"GIF87a", b"GIF89a")):
        detected_mime = "image/gif"
    elif (
        len(content) >= 12 and content.startswith(b"RIFF") and content[8:12] == b"WEBP"
    ):
        detected_mime = "image/webp"
    else:
        detected_mime = None
    if detected_mime is None or detected_mime != file.content_type:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file content does not match an allowed image type",
        )

    # Encode content as base64
    base64_data = base64.b64encode(content).decode("utf-8")

    # Generate unique filename with original extension
    original_filename = file.filename or "image"

    # Create database record with base64 data
    image = NoteImage(
        note_id=note_id,
        filename=f"{uuid.uuid4().hex}",  # Filename not used for storage anymore
        original_filename=original_filename,
        content_type=file.content_type,
        size=len(content),
        data=base64_data,
        created_at=datetime.now(UTC),
    )

    return create_image_repository(session, image)
