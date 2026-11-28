from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.templates.create_template_controller import (
    create_template_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.templates.template_create_schema import NoteTemplateCreate
from src.schemas.templates.template_read_schema import NoteTemplateRead

router = APIRouter(prefix="/templates", tags=["templates"])


@router.post("", response_model=NoteTemplateRead)
def create_template_route(
    data: NoteTemplateCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return create_template_controller(session, data, user.id)
