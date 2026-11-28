from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import Folder
from src.repositories.folders.get_folder_by_id_repository import (
    get_folder_by_id_repository,
)


def get_folder_service(session: Session, folder_id: str, user_id: str) -> Folder:
    folder = get_folder_by_id_repository(session, folder_id)
    if folder is None or folder.user_id != user_id:
        raise HTTPException(status_code=404, detail="Folder not found")
    return folder
