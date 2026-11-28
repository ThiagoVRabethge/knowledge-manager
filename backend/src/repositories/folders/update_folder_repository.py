from sqlmodel import Session

from src.domain.models import Folder


def update_folder_repository(session: Session, folder: Folder) -> Folder:
    session.add(folder)
    session.commit()
    session.refresh(folder)
    return folder
