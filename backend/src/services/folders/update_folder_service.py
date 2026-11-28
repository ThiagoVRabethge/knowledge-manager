from datetime import UTC, datetime

from sqlmodel import Session

from src.domain.models import Folder
from src.repositories.folders.update_folder_repository import (
    update_folder_repository,
)
from src.schemas.folders.folder_update_schema import FolderUpdate
from src.services.folders.get_folder_service import get_folder_service


def update_folder_service(
    session: Session, folder_id: str, data: FolderUpdate, user_id: str
) -> Folder:
    folder = get_folder_service(session, folder_id, user_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(folder, key, value)
    folder.updated_at = datetime.now(UTC)
    return update_folder_repository(session, folder)
