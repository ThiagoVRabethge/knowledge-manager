from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import NoteTemplate
from src.repositories.templates.get_template_by_id_repository import (
    get_template_by_id_repository,
)


def get_template_service(
    session: Session, template_id: str, user_id: str
) -> NoteTemplate:
    template = get_template_by_id_repository(session, template_id)
    if template is None or template.user_id != user_id:
        raise HTTPException(status_code=404, detail="Template not found")
    return template
