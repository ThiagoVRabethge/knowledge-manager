from sqlmodel import Session

from app.domain.models import Note
from src.services.notes.get_notes_service import get_notes_service


def get_notes_controller(
    session: Session, user_id: str, folder_id: str | None = None
) -> list[Note]:
    return get_notes_service(session, user_id, folder_id)
