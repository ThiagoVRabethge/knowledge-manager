from sqlmodel import Session

from src.services.sync.sync_user_data_service import sync_user_data_service


def sync_github_auto_controller(session: Session, user_id: str) -> dict:
    return sync_user_data_service(session, user_id)
