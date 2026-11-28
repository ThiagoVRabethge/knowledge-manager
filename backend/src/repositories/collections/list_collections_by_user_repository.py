from sqlmodel import Session, select

from src.domain.models import Collection


def list_collections_by_user_repository(
    session: Session, user_id: str
) -> list[Collection]:
    return list(
        session.exec(select(Collection).where(Collection.user_id == user_id)).all()
    )
