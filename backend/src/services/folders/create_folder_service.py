from sqlmodel import Session

from src.domain.models import Folder
from src.repositories.folders.create_folder_repository import (
    create_folder_repository,
)
from src.schemas.folders.folder_create_schema import FolderCreate


def create_folder_service(session: Session, data: FolderCreate, user_id: str) -> Folder:
    folder = Folder(**data.model_dump(), user_id=user_id)
    return create_folder_repository(session, folder)
