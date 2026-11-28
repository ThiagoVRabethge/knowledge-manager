from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.templates.get_template_controller import (
    get_template_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.templates.template_read_schema import NoteTemplateRead

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("/{template_id}", response_model=NoteTemplateRead)
def get_template_route(
    template_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return get_template_controller(session, template_id, user.id)
