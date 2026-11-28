from sqlmodel import Session

from src.domain.models import NoteTemplate


def update_template_repository(
    session: Session, template: NoteTemplate
) -> NoteTemplate:
    session.add(template)
    session.commit()
    session.refresh(template)
    return template
