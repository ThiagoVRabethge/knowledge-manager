from sqlmodel import Session

from src.domain.models import NoteTemplate
from src.services.templates.get_template_service import get_template_service


def get_template_controller(
    session: Session, template_id: str, user_id: str
) -> NoteTemplate:
    return get_template_service(session, template_id, user_id)
