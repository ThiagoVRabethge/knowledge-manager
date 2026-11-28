from datetime import UTC, datetime, timedelta

import argon2
from fastapi import Depends, HTTPException, Request, status
from jose import JWTError, jwt
from sqlmodel import Session

from src.domain.models import User
from src.infra.database import get_session
from src.infra.settings import settings

# Argon2 hasher
password_hasher = argon2.PasswordHasher()


def _prepare_password(password: str) -> str:
    # Limita o comprimento para evitar DoS (Argon2 lida bem, mas por segurança)
    return password[:1024]


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return password_hasher.verify(hashed, _prepare_password(plain))
    except (
        argon2.exceptions.VerificationError,
        argon2.exceptions.InvalidHashError,
    ):
        return False


def get_password_hash(password: str) -> str:
    return password_hasher.hash(_prepare_password(password))


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.now(UTC) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def get_current_user(
    request: Request,
    session: Session = Depends(get_session),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token = None
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
    else:
        token = request.cookies.get(settings.cookie_name) if request.cookies else None

    if not token:
        raise credentials_exception

    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = session.get(User, user_id)
    if user is None:
        raise credentials_exception
    return user
