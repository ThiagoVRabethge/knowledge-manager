from sqlmodel import Session

from src.domain.models import NoteTemplate
from src.schemas.templates.template_update_schema import NoteTemplateUpdate
from src.services.templates.update_template_service import update_template_service


def update_template_controller(
    session: Session,
    template_id: str,
    data: NoteTemplateUpdate,
    user_id: str,
) -> NoteTemplate:
    return update_template_service(session, template_id, data, user_id)
