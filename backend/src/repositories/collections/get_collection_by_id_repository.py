from sqlmodel import Session

from src.domain.models import Collection


def get_collection_by_id_repository(
    session: Session, collection_id: str
) -> Collection | None:
    return session.get(Collection, collection_id)
