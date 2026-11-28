from sqlmodel import Session

from src.domain.models import Collection
from src.schemas.collections.collection_create_schema import CollectionCreate
from src.services.collections.create_collection_service import (
    create_collection_service,
)


def create_collection_controller(
    session: Session, data: CollectionCreate, user_id: str
) -> Collection:
    return create_collection_service(session, data, user_id)
