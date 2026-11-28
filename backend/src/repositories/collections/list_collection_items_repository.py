from sqlmodel import Session, select

from src.domain.models import CollectionItem


def list_collection_items_repository(
    session: Session, collection_id: str
) -> list[CollectionItem]:
    statement = select(CollectionItem).where(
        CollectionItem.collection_id == collection_id
    )
    return list(session.exec(statement).all())
