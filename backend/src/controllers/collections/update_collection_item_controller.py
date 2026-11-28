from sqlmodel import Session

from src.domain.models import CollectionItem
from src.schemas.collections.collection_item_update_schema import (
    CollectionItemUpdate,
)
from src.services.collections.update_collection_item_service import (
    update_collection_item_service,
)


def update_collection_item_controller(
    session: Session, item_id: str, data: CollectionItemUpdate, user_id: str
) -> CollectionItem:
    return update_collection_item_service(session, item_id, data, user_id)
