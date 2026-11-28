from sqlmodel import Session

from src.domain.models import NoteTemplate
from src.repositories.templates.list_templates_by_user_repository import (
    list_templates_by_user_repository,
)


def list_templates_service(session: Session, user_id: str) -> list[NoteTemplate]:
    return list_templates_by_user_repository(session, user_id)
