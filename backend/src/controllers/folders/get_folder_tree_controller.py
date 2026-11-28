from sqlmodel import Session

from src.schemas.folders.folder_tree_schema import FolderTree
from src.services.folders.get_folder_tree_service import get_folder_tree_service


def get_folder_tree_controller(session: Session, user_id: str) -> list[FolderTree]:
    return get_folder_tree_service(session, user_id)
