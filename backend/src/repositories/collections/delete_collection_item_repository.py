from sqlmodel import Session

from src.domain.models import CollectionItem


def delete_collection_item_repository(session: Session, item_id: str) -> None:
    item = session.get(CollectionItem, item_id)
    if item:
        session.delete(item)
        session.commit()
