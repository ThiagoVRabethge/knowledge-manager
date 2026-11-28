from sqlmodel import Session

from src.domain.models import Note
from src.repositories.notes.create_note_repository import create_note_repository
from src.schemas.notes.note_create_schema import NoteCreate


def create_note_service(data: NoteCreate, user_id: str, session: Session) -> Note:
    note = Note(**data.model_dump(), user_id=user_id)
    return create_note_repository(session, note)
