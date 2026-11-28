from sqlmodel import Session

from src.domain.models import Note


def get_note_by_id_repository(session: Session, note_id: str) -> Note | None:
    return session.get(Note, note_id)
