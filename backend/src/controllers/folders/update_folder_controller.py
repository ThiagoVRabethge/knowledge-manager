from sqlmodel import Session

from src.domain.models import Folder
from src.schemas.folders.folder_update_schema import FolderUpdate
from src.services.folders.update_folder_service import update_folder_service


def update_folder_controller(
    session: Session, folder_id: str, data: FolderUpdate, user_id: str
) -> Folder:
    return update_folder_service(session, folder_id, data, user_id)
