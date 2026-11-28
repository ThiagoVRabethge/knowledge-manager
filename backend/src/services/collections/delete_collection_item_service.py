from sqlmodel import Session

from src.repositories.collections.delete_collection_item_repository import (
    delete_collection_item_repository,
)
from src.services.collections.get_collection_item_service import (
    get_collection_item_service,
)


def delete_collection_item_service(
    session: Session, item_id: str, user_id: str
) -> None:
    item = get_collection_item_service(session, item_id, user_id)
    delete_collection_item_repository(session, item.id)
