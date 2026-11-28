from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import CollectionItem
from src.repositories.collections.get_collection_by_id_repository import (
    get_collection_by_id_repository,
)
from src.repositories.collections.get_collection_item_by_id_repository import (
    get_collection_item_by_id_repository,
)


def get_collection_item_service(
    session: Session, item_id: str, user_id: str
) -> CollectionItem:
    item = get_collection_item_by_id_repository(session, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    collection = get_collection_by_id_repository(session, item.collection_id)
    if collection is None or collection.user_id != user_id:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
