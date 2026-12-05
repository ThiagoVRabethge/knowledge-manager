from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.boxes.box_schema import BoxCreate, BoxRead
from src.services.boxes.boxes_service import create_box_service, list_boxes_service

router = APIRouter(prefix="/boxes", tags=["boxes"])


@router.get("", response_model=list[BoxRead])
def list_boxes_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> list[BoxRead]:
    return list_boxes_service(session, user.id)


@router.post("", response_model=BoxRead)
def create_box_route(
    data: BoxCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> BoxRead:
    return create_box_service(session, user.id, data.name)
