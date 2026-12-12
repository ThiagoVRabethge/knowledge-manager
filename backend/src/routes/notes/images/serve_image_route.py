import base64
import binascii

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlmodel import Session

from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.repositories.notes.get_note_by_id_repository import (
    get_note_by_id_repository,
)
from src.repositories.notes.images.get_image_by_id_repository import (
    get_image_by_id_repository,
)

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("/images/{image_id}/file")
def serve_image_route(
    image_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> Response:
    # Get image
    image = get_image_by_id_repository(session, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="Image not found")

    # Verify ownership through note
    note = get_note_by_id_repository(session, image.note_id)
    if note is None or note.user_id != user.id:
        raise HTTPException(status_code=404, detail="Image not found")

    # Return image data as base64
    try:
        content = base64.b64decode(image.data, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(status_code=404, detail="Image not found") from None

    safe_filename = "".join(
        character if character.isascii() and character.isalnum() else "-"
        for character in image.original_filename
    ).strip("-")
    safe_filename = safe_filename or "image"
    return Response(
        content=content,
        media_type=image.content_type,
        headers={
            "Content-Disposition": f'inline; filename="{safe_filename}"',
            "X-Content-Type-Options": "nosniff",
        },
    )
