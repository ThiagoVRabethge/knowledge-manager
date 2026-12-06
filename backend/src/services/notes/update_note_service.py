from datetime import UTC, datetime

from sqlmodel import Session

from src.domain.models import Note
from src.repositories.notes.update_note_repository import update_note_repository
from src.schemas.notes.note_update_schema import NoteUpdate
from src.services.folders.get_folder_service import get_folder_service
from src.services.notes.get_note_by_id_service import get_note_by_id_service


def update_note_service(
    session: Session, note_id: str, data: NoteUpdate, user_id: str
) -> Note:
    note = get_note_by_id_service(session, note_id, user_id)
    updates = data.model_dump(exclude_unset=True)
    folder_id = updates.get("folder_id")
    if folder_id:
        get_folder_service(session, folder_id, user_id)
    for key, value in updates.items():
        setattr(note, key, value)
    note.updated_at = datetime.now(UTC)
    return update_note_repository(session, note)
