from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.templates.list_templates_controller import (
    list_templates_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.templates.template_read_schema import NoteTemplateRead

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("", response_model=list[NoteTemplateRead])
def list_templates_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return list_templates_controller(session, user.id)
