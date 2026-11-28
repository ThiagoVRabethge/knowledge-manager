from datetime import UTC, datetime

from sqlmodel import Session

from src.domain.models import NoteTemplate
from src.repositories.templates.update_template_repository import (
    update_template_repository,
)
from src.schemas.templates.template_update_schema import NoteTemplateUpdate
from src.services.templates.get_template_service import get_template_service


def update_template_service(
    session: Session, template_id: str, data: NoteTemplateUpdate, user_id: str
) -> NoteTemplate:
    template = get_template_service(session, template_id, user_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(template, key, value)
    template.updated_at = datetime.now(UTC)
    return update_template_repository(session, template)
