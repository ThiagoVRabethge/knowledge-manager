from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import Collection
from src.repositories.collections.get_collection_by_id_repository import (
    get_collection_by_id_repository,
)


def get_collection_service(
    session: Session, collection_id: str, user_id: str
) -> Collection:
    collection = get_collection_by_id_repository(session, collection_id)
    if collection is None or collection.user_id != user_id:
        raise HTTPException(status_code=404, detail="Collection not found")
    return collection
