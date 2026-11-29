import base64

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
    return Response(
        content=base64.b64decode(image.data),
        media_type=image.content_type,
        headers={"Content-Disposition": f"inline; filename={image.original_filename}"}
    )