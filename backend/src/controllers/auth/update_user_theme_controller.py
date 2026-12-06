from sqlmodel import Session

from src.domain.models import User
from src.schemas.auth.theme_schema import UserTheme
from src.services.auth.update_user_theme_service import update_user_theme_service


def update_user_theme_controller(
    session: Session, user: User, theme: UserTheme
) -> User:
    return update_user_theme_service(session, user, theme)
