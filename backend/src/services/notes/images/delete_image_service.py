
from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import NoteImage
from src.repositories.notes.images.delete_image_repository import (
    delete_image_repository,
)
from src.repositories.notes.images.get_image_by_id_repository import (
    get_image_by_id_repository,
)


def delete_image_service(
    session: Session, image_id: str, user_id: str
) -> NoteImage | None:
    # Get image
    image = get_image_by_id_repository(session, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="Image not found")

    # Verify ownership through note
    from src.repositories.notes.get_note_by_id_repository import (
        get_note_by_id_repository,
    )

    note = get_note_by_id_repository(session, image.note_id)
    if note is None or note.user_id != user_id:
        raise HTTPException(status_code=404, detail="Image not found")

    # Delete database record (no file system cleanup needed for base64 storage)
    deleted_image = delete_image_repository(session, image)
    return deleted_image