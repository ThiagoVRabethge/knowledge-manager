from datetime import UTC, datetime

from sqlmodel import Session

from app.domain.models import Note
from src.repositories.notes.update_note_repository import update_note_repository
from src.schemas.notes.note_update_schema import NoteUpdate
from src.services.notes.get_note_by_id_service import get_note_by_id_service
from src.services.notes.sync_github_after_note_change_service import (
    sync_github_after_note_change_service,
)


def update_note_service(
    session: Session, note_id: str, data: NoteUpdate, user_id: str
) -> Note:
    note = get_note_by_id_service(session, note_id, user_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(note, key, value)
    note.updated_at = datetime.now(UTC)
    updated_note = update_note_repository(session, note)
    sync_github_after_note_change_service(session, user_id)
    return updated_note
