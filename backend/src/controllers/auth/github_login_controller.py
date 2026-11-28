from sqlmodel import Session

from src.schemas.auth.token_schema import Token
from src.services.auth.github_login_service import github_login_service


def github_login_controller(session: Session, code: str) -> Token:
    return github_login_service(session, code)
