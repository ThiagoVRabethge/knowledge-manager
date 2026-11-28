from sqlmodel import Session

from src.services.collections.delete_collection_item_service import (
    delete_collection_item_service,
)


def delete_collection_item_controller(
    session: Session, item_id: str, user_id: str
) -> None:
    delete_collection_item_service(session, item_id, user_id)
