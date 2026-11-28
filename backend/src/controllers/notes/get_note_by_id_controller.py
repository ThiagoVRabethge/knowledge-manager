from sqlmodel import Session

from app.domain.models import Note
from src.services.notes.get_note_by_id_service import get_note_by_id_service


def get_note_by_id_controller(session: Session, note_id: str, user_id: str) -> Note:
    return get_note_by_id_service(session, note_id, user_id)
