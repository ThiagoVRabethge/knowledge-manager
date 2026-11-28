from sqlmodel import Session

from app.domain.models import Note
from src.schemas.notes.note_update_schema import NoteUpdate
from src.services.notes.update_note_service import update_note_service


def update_note_controller(
    session: Session, note_id: str, data: NoteUpdate, user_id: str
) -> Note:
    return update_note_service(session, note_id, data, user_id)
