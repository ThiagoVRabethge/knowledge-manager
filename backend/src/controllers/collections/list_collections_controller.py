from sqlmodel import Session

from src.domain.models import Collection
from src.services.collections.list_collections_service import (
    list_collections_service,
)


def list_collections_controller(session: Session, user_id: str) -> list[Collection]:
    return list_collections_service(session, user_id)
