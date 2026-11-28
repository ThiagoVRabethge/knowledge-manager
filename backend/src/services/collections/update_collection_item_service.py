from datetime import UTC, datetime

from sqlmodel import Session

from src.domain.models import CollectionItem
from src.repositories.collections.update_collection_item_repository import (
    update_collection_item_repository,
)
from src.schemas.collections.collection_item_update_schema import (
    CollectionItemUpdate,
)
from src.services.collections.get_collection_item_service import (
    get_collection_item_service,
)


def update_collection_item_service(
    session: Session, item_id: str, data: CollectionItemUpdate, user_id: str
) -> CollectionItem:
    item = get_collection_item_service(session, item_id, user_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    item.updated_at = datetime.now(UTC)
    return update_collection_item_repository(session, item)
