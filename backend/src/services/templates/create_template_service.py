from sqlmodel import Session

from src.domain.models import NoteTemplate
from src.repositories.templates.create_template_repository import (
    create_template_repository,
)
from src.schemas.templates.template_create_schema import NoteTemplateCreate


def create_template_service(
    session: Session, data: NoteTemplateCreate, user_id: str
) -> NoteTemplate:
    template = NoteTemplate(**data.model_dump(), user_id=user_id)
    return create_template_repository(session, template)
