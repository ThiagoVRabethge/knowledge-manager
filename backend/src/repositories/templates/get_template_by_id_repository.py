from sqlmodel import Session

from src.domain.models import NoteTemplate


def get_template_by_id_repository(
    session: Session, template_id: str
) -> NoteTemplate | None:
    return session.get(NoteTemplate, template_id)
