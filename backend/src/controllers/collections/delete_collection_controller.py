from sqlmodel import Session

from src.services.collections.delete_collection_service import (
    delete_collection_service,
)


def delete_collection_controller(
    session: Session, collection_id: str, user_id: str
) -> None:
    delete_collection_service(session, collection_id, user_id)
