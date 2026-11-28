from sqlmodel import Session

from src.domain.models import Collection
from src.schemas.collections.collection_update_schema import CollectionUpdate
from src.services.collections.update_collection_service import (
    update_collection_service,
)


def update_collection_controller(
    session: Session, collection_id: str, data: CollectionUpdate, user_id: str
) -> Collection:
    return update_collection_service(session, collection_id, data, user_id)
