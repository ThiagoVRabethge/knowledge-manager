from sqlmodel import Session

from app.domain.models import Note
from src.repositories.notes.create_note_repository import create_note_repository
from src.schemas.notes.note_create_schema import NoteCreate
from src.services.notes.sync_github_after_note_change_service import (
    sync_github_after_note_change_service,
)


def create_note_service(data: NoteCreate, user_id: str, session: Session) -> Note:
    note = Note(**data.model_dump(), user_id=user_id)
    created_note = create_note_repository(session, note)
    sync_github_after_note_change_service(session, user_id)
    return created_note
