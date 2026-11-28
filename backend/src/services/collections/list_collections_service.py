from sqlmodel import Session

from src.domain.models import Collection
from src.repositories.collections.list_collections_by_user_repository import (
    list_collections_by_user_repository,
)


def list_collections_service(session: Session, user_id: str) -> list[Collection]:
    return list_collections_by_user_repository(session, user_id)
