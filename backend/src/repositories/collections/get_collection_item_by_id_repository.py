from sqlmodel import Session

from src.domain.models import CollectionItem


def get_collection_item_by_id_repository(
    session: Session, item_id: str
) -> CollectionItem | None:
    return session.get(CollectionItem, item_id)
