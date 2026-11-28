from datetime import UTC, datetime

from sqlmodel import Session

from src.domain.models import Collection
from src.repositories.collections.update_collection_repository import (
    update_collection_repository,
)
from src.schemas.collections.collection_update_schema import CollectionUpdate
from src.services.collections.get_collection_service import get_collection_service


def update_collection_service(
    session: Session, collection_id: str, data: CollectionUpdate, user_id: str
) -> Collection:
    collection = get_collection_service(session, collection_id, user_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(collection, key, value)
    collection.updated_at = datetime.now(UTC)
    return update_collection_repository(session, collection)
