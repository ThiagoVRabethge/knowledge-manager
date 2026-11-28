from sqlmodel import Session

from src.domain.models import Folder
from src.schemas.folders.folder_create_schema import FolderCreate
from src.services.folders.create_folder_service import create_folder_service


def create_folder_controller(
    session: Session, data: FolderCreate, user_id: str
) -> Folder:
    return create_folder_service(session, data, user_id)
