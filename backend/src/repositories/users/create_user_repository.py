from sqlmodel import Session

from src.domain.models import User


def create_user_repository(session: Session, user: User) -> User:
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
