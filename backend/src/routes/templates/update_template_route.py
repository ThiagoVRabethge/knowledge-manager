from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.templates.update_template_controller import (
    update_template_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.templates.template_read_schema import NoteTemplateRead
from src.schemas.templates.template_update_schema import NoteTemplateUpdate

router = APIRouter(prefix="/templates", tags=["templates"])


@router.patch("/{template_id}", response_model=NoteTemplateRead)
def update_template_route(
    template_id: str,
    data: NoteTemplateUpdate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return update_template_controller(session, template_id, data, user.id)
