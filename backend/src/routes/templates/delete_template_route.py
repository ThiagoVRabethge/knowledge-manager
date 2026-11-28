from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.templates.delete_template_controller import (
    delete_template_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user

router = APIRouter(prefix="/templates", tags=["templates"])


@router.delete("/{template_id}")
def delete_template_route(
    template_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    delete_template_controller(session, template_id, user.id)
    return {"ok": True}
