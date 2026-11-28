from sqlmodel import Session, select

from src.domain.models import Note


def get_notes_by_user_repository(session: Session, user_id: str) -> list[Note]:
    return session.exec(select(Note).where(Note.user_id == user_id)).all()
