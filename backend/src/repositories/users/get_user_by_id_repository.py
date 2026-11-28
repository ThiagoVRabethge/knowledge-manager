from sqlmodel import Session

from src.domain.models import User


def get_user_by_id_repository(session: Session, user_id: str) -> User | None:
    return session.get(User, user_id)
