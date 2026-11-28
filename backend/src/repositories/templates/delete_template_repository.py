from sqlmodel import Session

from src.domain.models import NoteTemplate


def delete_template_repository(session: Session, template_id: str) -> None:
    template = session.get(NoteTemplate, template_id)
    if template:
        session.delete(template)
        session.commit()
