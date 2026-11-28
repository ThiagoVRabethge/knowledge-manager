from sqlmodel import Session

from src.domain.models import NoteTemplate
from src.schemas.templates.template_create_schema import NoteTemplateCreate
from src.services.templates.create_template_service import create_template_service


def create_template_controller(
    session: Session, data: NoteTemplateCreate, user_id: str
) -> NoteTemplate:
    return create_template_service(session, data, user_id)
