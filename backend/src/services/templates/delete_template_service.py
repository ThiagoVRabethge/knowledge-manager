from sqlmodel import Session

from src.repositories.templates.delete_template_repository import (
    delete_template_repository,
)
from src.services.templates.get_template_service import get_template_service


def delete_template_service(session: Session, template_id: str, user_id: str) -> None:
    template = get_template_service(session, template_id, user_id)
    delete_template_repository(session, template.id)
