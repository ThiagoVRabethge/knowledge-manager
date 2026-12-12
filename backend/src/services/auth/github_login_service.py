import secrets
from datetime import timedelta

import requests
from fastapi import HTTPException
from sqlmodel import Session

from src.domain.models import User
from src.infra.security import create_access_token, encrypt_secret, get_password_hash
from src.infra.settings import settings
from src.repositories.users.create_user_repository import create_user_repository
from src.repositories.users.get_user_by_email_repository import (
    get_user_by_email_repository,
)
from src.repositories.users.update_user_repository import update_user_repository
from src.schemas.auth.token_schema import Token
from src.services.auth.exchange_github_code_service import (
    exchange_github_code_service,
)
from src.services.auth.get_github_user_email_service import (
    get_github_user_email_service,
)


def github_login_service(session: Session, code: str) -> Token:
    try:
        access_token = exchange_github_code_service(code)
        github_user = get_github_user_email_service(access_token)
    except (requests.RequestException, ValueError) as error:
        raise HTTPException(
            status_code=400,
            detail=f"GitHub authentication failed: {error}",
        ) from error

    email = github_user.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Email not available from GitHub")

    user = get_user_by_email_repository(session, email)
    if user is None:
        user = User(
            email=email,
            hashed_password=get_password_hash(secrets.token_urlsafe(32)),
            github_access_token=encrypt_secret(access_token),
        )
        user = create_user_repository(session, user)
    else:
        user.github_access_token = encrypt_secret(access_token)
        user = update_user_repository(session, user)

    token = create_access_token(
        data={"sub": user.id},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return Token(access_token=token, token_type="bearer")
