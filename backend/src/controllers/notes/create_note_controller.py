from sqlmodel import Session

from app.domain.models import Note
from src.schemas.notes.note_create_schema import NoteCreate
from src.services.notes.create_note_service import create_note_service


def create_note_controller(data: NoteCreate, user_id: str, session: Session) -> Note:
    return create_note_service(data, user_id, session)
