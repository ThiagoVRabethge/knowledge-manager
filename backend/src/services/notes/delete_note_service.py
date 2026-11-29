from sqlmodel import Session, select

from src.domain.models import NoteImage
from src.repositories.notes.delete_note_repository import delete_note_repository
from src.repositories.notes.images.delete_image_repository import (
    delete_image_repository,
)
from src.services.notes.get_note_by_id_service import get_note_by_id_service


def delete_note_service(session: Session, note_id: str, user_id: str) -> None:
    note = get_note_by_id_service(session, note_id, user_id)

    # Delete associated image records (no file system cleanup needed for base64 storage)
    images = session.exec(
        select(NoteImage).where(NoteImage.note_id == note.id)
    ).all()
    for image in images:
        # Delete the image record
        delete_image_repository(session, image)
    # Now delete the note
    delete_note_repository(session, note.id)