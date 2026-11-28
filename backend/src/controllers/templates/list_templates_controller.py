from sqlmodel import Session

from src.domain.models import NoteTemplate
from src.services.templates.list_templates_service import list_templates_service


def list_templates_controller(session: Session, user_id: str) -> list[NoteTemplate]:
    return list_templates_service(session, user_id)
