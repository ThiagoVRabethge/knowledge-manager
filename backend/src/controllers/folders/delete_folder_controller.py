from sqlmodel import Session

from src.services.folders.delete_folder_service import delete_folder_service


def delete_folder_controller(session: Session, folder_id: str, user_id: str) -> None:
    delete_folder_service(session, folder_id, user_id)
