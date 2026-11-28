import io

from sqlmodel import Session

from src.services.export.export_markdown_service import export_markdown_service


def export_markdown_controller(session: Session, user_id: str) -> io.BytesIO:
    return export_markdown_service(session, user_id)
