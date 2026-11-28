from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.collections.list_collection_items_controller import (
    list_collection_items_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.collections.collection_item_read_schema import (
    CollectionItemRead,
)

router = APIRouter(prefix="/collections", tags=["collections"])


@router.get("/{collection_id}/items", response_model=list[CollectionItemRead])
def list_collection_items_route(
    collection_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return list_collection_items_controller(session, collection_id, user.id)
