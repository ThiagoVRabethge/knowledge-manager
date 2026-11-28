from sqlmodel import Session

from src.domain.models import CollectionItem


def update_collection_item_repository(
    session: Session, item: CollectionItem
) -> CollectionItem:
    session.add(item)
    session.commit()
    session.refresh(item)
    return item
