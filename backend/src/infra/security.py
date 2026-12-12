import base64
import hashlib
from datetime import UTC, datetime, timedelta

import argon2
from cryptography.fernet import Fernet, InvalidToken
from fastapi import Depends, HTTPException, Request, status
from jose import JWTError, jwt
from sqlmodel import Session

from src.domain.models import User
from src.infra.database import get_session
from src.infra.settings import settings

# Argon2 hasher
password_hasher = argon2.PasswordHasher()
ENCRYPTED_TOKEN_PREFIX = "enc:v1:"


def _token_cipher() -> Fernet:
    key = base64.urlsafe_b64encode(
        hashlib.sha256(settings.secret_key.encode("utf-8")).digest()
    )
    return Fernet(key)


def encrypt_secret(value: str) -> str:
    if not value:
        return value
    if value.startswith(ENCRYPTED_TOKEN_PREFIX):
        return value
    encrypted = _token_cipher().encrypt(value.encode("utf-8")).decode("ascii")
    return f"{ENCRYPTED_TOKEN_PREFIX}{encrypted}"


def decrypt_secret(value: str) -> str:
    if not value or not value.startswith(ENCRYPTED_TOKEN_PREFIX):
        return value
    try:
        encrypted = value.removeprefix(ENCRYPTED_TOKEN_PREFIX)
        return _token_cipher().decrypt(encrypted.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeDecodeError, ValueError):
        raise HTTPException(
            status_code=500,
            detail="Stored credential could not be decrypted",
        ) from None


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


def create_oauth_state(purpose: str, user_id: str | None = None) -> str:
    if purpose not in {"login", "sync"}:
        raise ValueError("Invalid OAuth purpose")
    payload = {
        "purpose": purpose,
        "nonce": datetime.now(UTC).timestamp(),
        "exp": datetime.now(UTC) + timedelta(minutes=10),
    }
    if user_id:
        payload["sub"] = user_id
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def verify_oauth_state(state: str, purpose: str, user_id: str | None = None) -> None:
    try:
        payload = jwt.decode(
            state,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
    except JWTError as error:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OAuth state",
        ) from error
    if payload.get("purpose") != purpose:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")
    if user_id and payload.get("sub") != user_id:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")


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
