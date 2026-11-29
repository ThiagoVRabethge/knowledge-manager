from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.repositories.notes.get_note_by_id_repository import get_note_by_id_repository
from src.repositories.notes.images.get_image_by_id_repository import (
    get_image_by_id_repository,
)

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("/images/{image_id}/data")
def get_image_route(
    image_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Get image data as base64 for authenticated access."""
    # Get image
    image = get_image_by_id_repository(session, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="Image not found")

    # Verify ownership through note
    note = get_note_by_id_repository(session, image.note_id)
    if note is None or note.user_id != user.id:
        raise HTTPException(status_code=404, detail="Image not found")

    # Return image data with base64 encoding
    return {
        "id": image.id,
        "note_id": image.note_id,
        "filename": image.filename,
        "original_filename": image.original_filename,
        "content_type": image.content_type,
        "size": image.size,
        "data": image.data,
        "created_at": image.created_at.isoformat(),
    }