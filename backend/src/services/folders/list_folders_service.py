from sqlmodel import Session

from src.domain.models import Folder
from src.repositories.folders.list_folders_by_user_repository import (
    list_folders_by_user_repository,
)


def list_folders_service(session: Session, user_id: str) -> list[Folder]:
    return list_folders_by_user_repository(session, user_id)
