from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.collections.get_collection_controller import (
    get_collection_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.collections.collection_with_items_schema import CollectionWithItems

router = APIRouter(prefix="/collections", tags=["collections"])


@router.get("/{collection_id}", response_model=CollectionWithItems)
def get_collection_route(
    collection_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return get_collection_controller(session, collection_id, user.id)
