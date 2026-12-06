from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.auth.update_user_theme_controller import (
    update_user_theme_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.auth.theme_schema import UserTheme
from src.schemas.auth.user_read_schema import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.patch("/theme", response_model=UserRead)
def update_user_theme_route(
    theme: UserTheme,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> User:
    return update_user_theme_controller(session, user, theme)
