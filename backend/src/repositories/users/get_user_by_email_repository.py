from sqlmodel import Session, select

from src.domain.models import User


def get_user_by_email_repository(session: Session, email: str) -> User | None:
    return session.exec(select(User).where(User.email == email)).first()
