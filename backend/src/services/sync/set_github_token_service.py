from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import User
from src.infra.security import encrypt_secret
from src.repositories.users.get_user_by_id_repository import (
    get_user_by_id_repository,
)
from src.repositories.users.update_user_repository import update_user_repository


def set_github_token_service(session: Session, user_id: str, access_token: str) -> User:
    user = get_user_by_id_repository(session, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    user.github_access_token = encrypt_secret(access_token)
    return update_user_repository(session, user)
