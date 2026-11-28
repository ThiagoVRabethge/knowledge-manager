from sqlmodel import Session

from src.domain.models import Note
from src.services.notes.search_notes_service import search_notes_service


def search_notes_controller(session: Session, user_id: str, query: str) -> list[Note]:
    return search_notes_service(session, user_id, query)
