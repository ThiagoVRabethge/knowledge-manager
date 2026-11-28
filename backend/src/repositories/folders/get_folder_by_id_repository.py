from sqlmodel import Session

from src.domain.models import Folder


def get_folder_by_id_repository(session: Session, folder_id: str) -> Folder | None:
    return session.get(Folder, folder_id)
