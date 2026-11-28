from sqlmodel import Session

from src.domain.models import Collection
from src.repositories.collections.create_collection_repository import (
    create_collection_repository,
)
from src.schemas.collections.collection_create_schema import CollectionCreate


def create_collection_service(
    session: Session, data: CollectionCreate, user_id: str
) -> Collection:
    collection = Collection(**data.model_dump(), user_id=user_id)
    return create_collection_repository(session, collection)
