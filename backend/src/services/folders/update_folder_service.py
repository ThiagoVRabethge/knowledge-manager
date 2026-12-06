from datetime import UTC, datetime

from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import Folder
from src.repositories.folders.update_folder_repository import (
    update_folder_repository,
)
from src.schemas.folders.folder_update_schema import FolderUpdate
from src.services.folders.get_folder_service import get_folder_service


def _validate_folder_move(
    session: Session, folder: Folder, parent_id: str | None, user_id: str
) -> None:
    visited: set[str] = set()
    current_id = parent_id
    while current_id:
        if current_id == folder.id:
            raise HTTPException(
                status_code=422,
                detail="Uma pasta não pode ser movida para dentro de si.",
            )
        if current_id in visited:
            raise HTTPException(
                status_code=409, detail="A estrutura de pastas contém um ciclo."
            )
        visited.add(current_id)
        current_id = get_folder_service(session, current_id, user_id).parent_id


def update_folder_service(
    session: Session, folder_id: str, data: FolderUpdate, user_id: str
) -> Folder:
    folder = get_folder_service(session, folder_id, user_id)
    updates = data.model_dump(exclude_unset=True)
    if "parent_id" in updates:
        if updates["parent_id"]:
            get_folder_service(session, updates["parent_id"], user_id)
        _validate_folder_move(session, folder, updates["parent_id"], user_id)
    for key, value in updates.items():
        setattr(folder, key, value)
    folder.updated_at = datetime.now(UTC)
    return update_folder_repository(session, folder)
