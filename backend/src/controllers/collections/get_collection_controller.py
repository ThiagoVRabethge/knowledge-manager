from sqlmodel import Session

from src.schemas.collections.collection_with_items_schema import CollectionWithItems
from src.services.collections.get_collection_service import get_collection_service
from src.services.collections.list_collection_items_service import (
    list_collection_items_service,
)


def get_collection_controller(
    session: Session, collection_id: str, user_id: str
) -> CollectionWithItems:
    collection = get_collection_service(session, collection_id, user_id)
    items = list_collection_items_service(session, collection_id, user_id)
    return CollectionWithItems(
        id=collection.id,
        name=collection.name,
        user_id=collection.user_id,
        created_at=collection.created_at,
        updated_at=collection.updated_at,
        items=items,
    )
