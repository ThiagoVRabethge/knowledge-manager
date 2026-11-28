from sqlmodel import Session, select

from src.domain.models import Folder


def list_folders_by_user_repository(session: Session, user_id: str) -> list[Folder]:
    return list(session.exec(select(Folder).where(Folder.user_id == user_id)).all())
