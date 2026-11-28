from sqlmodel import Session

from src.domain.models import Folder
from src.services.folders.list_folders_service import list_folders_service


def list_folders_controller(session: Session, user_id: str) -> list[Folder]:
    return list_folders_service(session, user_id)
