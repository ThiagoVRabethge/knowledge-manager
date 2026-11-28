from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.collections.list_collections_controller import (
    list_collections_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.collections.collection_read_schema import CollectionRead

router = APIRouter(prefix="/collections", tags=["collections"])


@router.get("", response_model=list[CollectionRead])
def list_collections_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return list_collections_controller(session, user.id)
