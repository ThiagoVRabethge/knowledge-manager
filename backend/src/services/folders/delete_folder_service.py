from sqlmodel import Session

from src.repositories.folders.delete_folder_repository import (
    delete_folder_repository,
)
from src.services.folders.get_folder_service import get_folder_service


def delete_folder_service(session: Session, folder_id: str, user_id: str) -> None:
    folder = get_folder_service(session, folder_id, user_id)
    delete_folder_repository(session, folder.id)
