from sqlmodel import Session

from src.domain.models import Note


def update_note_repository(session: Session, note: Note) -> Note:
    session.add(note)
    session.commit()
    session.refresh(note)
    return note
