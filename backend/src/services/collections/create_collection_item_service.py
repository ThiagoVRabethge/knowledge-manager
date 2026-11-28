from sqlmodel import Session

from src.domain.models import CollectionItem
from src.repositories.collections.create_collection_item_repository import (
    create_collection_item_repository,
)
from src.schemas.collections.collection_item_create_schema import (
    CollectionItemCreate,
)
from src.services.collections.get_collection_service import get_collection_service


def create_collection_item_service(
    session: Session,
    collection_id: str,
    data: CollectionItemCreate,
    user_id: str,
) -> CollectionItem:
    collection = get_collection_service(session, collection_id, user_id)
    item = CollectionItem(**data.model_dump(), collection_id=collection.id)
    return create_collection_item_repository(session, item)
