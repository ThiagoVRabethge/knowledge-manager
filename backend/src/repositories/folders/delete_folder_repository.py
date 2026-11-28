from sqlmodel import Session

from src.domain.models import Folder


def delete_folder_repository(session: Session, folder_id: str) -> None:
    folder = session.get(Folder, folder_id)
    if folder:
        session.delete(folder)
        session.commit()
