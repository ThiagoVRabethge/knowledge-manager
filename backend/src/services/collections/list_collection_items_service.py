from sqlmodel import Session

from src.domain.models import CollectionItem
from src.repositories.collections.list_collection_items_repository import (
    list_collection_items_repository,
)
from src.services.collections.get_collection_service import get_collection_service


def list_collection_items_service(
    session: Session, collection_id: str, user_id: str
) -> list[CollectionItem]:
    collection = get_collection_service(session, collection_id, user_id)
    return list_collection_items_repository(session, collection.id)
