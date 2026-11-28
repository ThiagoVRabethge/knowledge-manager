from sqlmodel import Session

from src.domain.models import Note
from src.repositories.notes.get_notes_by_user_repository import (
    get_notes_by_user_repository,
)


def get_notes_service(
    session: Session, user_id: str, folder_id: str | None = None
) -> list[Note]:
    notes = get_notes_by_user_repository(session, user_id)
    if folder_id:
        notes = [note for note in notes if note.folder_id == folder_id]
    return notes
