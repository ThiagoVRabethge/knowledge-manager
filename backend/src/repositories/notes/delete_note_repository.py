from sqlmodel import Session

from src.domain.models import Note


def delete_note_repository(session: Session, note_id: str) -> None:
    note = session.get(Note, note_id)
    if note is not None:
        session.delete(note)
        session.commit()
