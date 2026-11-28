from sqlmodel import Session

from src.domain.models import Folder
from src.services.folders.get_folder_service import get_folder_service


def get_folder_controller(session: Session, folder_id: str, user_id: str) -> Folder:
    return get_folder_service(session, folder_id, user_id)
