from sqlmodel import Session

from src.services.templates.delete_template_service import delete_template_service


def delete_template_controller(
    session: Session, template_id: str, user_id: str
) -> None:
    delete_template_service(session, template_id, user_id)
