from sqlmodel import Session

from src.domain.models import CollectionItem
from src.services.collections.list_collection_items_service import (
    list_collection_items_service,
)


def list_collection_items_controller(
    session: Session, collection_id: str, user_id: str
) -> list[CollectionItem]:
    return list_collection_items_service(session, collection_id, user_id)
