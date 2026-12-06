from sqlmodel import Session

from src.domain.models import User
from src.repositories.users.update_user_repository import update_user_repository
from src.schemas.auth.theme_schema import UserTheme


def update_user_theme_service(session: Session, user: User, theme: UserTheme) -> User:
    user.theme = theme.model_dump()
    return update_user_repository(session, user)
