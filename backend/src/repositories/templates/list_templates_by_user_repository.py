from sqlmodel import Session, select

from src.domain.models import NoteTemplate


def list_templates_by_user_repository(
    session: Session, user_id: str
) -> list[NoteTemplate]:
    statement = select(NoteTemplate).where(NoteTemplate.user_id == user_id)
    return list(session.exec(statement).all())
