from sqlmodel import Session

from src.domain.models import CollectionItem
from src.schemas.collections.collection_item_create_schema import (
    CollectionItemCreate,
)
from src.services.collections.create_collection_item_service import (
    create_collection_item_service,
)


def create_collection_item_controller(
    session: Session,
    collection_id: str,
    data: CollectionItemCreate,
    user_id: str,
) -> CollectionItem:
    return create_collection_item_service(session, collection_id, data, user_id)
