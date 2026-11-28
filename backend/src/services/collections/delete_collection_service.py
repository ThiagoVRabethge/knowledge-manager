from sqlmodel import Session

from src.repositories.collections.delete_collection_repository import (
    delete_collection_repository,
)
from src.services.collections.get_collection_service import get_collection_service


def delete_collection_service(
    session: Session, collection_id: str, user_id: str
) -> None:
    collection = get_collection_service(session, collection_id, user_id)
    delete_collection_repository(session, collection.id)
