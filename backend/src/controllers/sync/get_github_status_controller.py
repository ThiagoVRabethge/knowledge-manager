from fastapi import HTTPException
from sqlmodel import Session

from src.infra.security import decrypt_secret, encrypt_secret
from src.repositories.users.get_user_by_id_repository import (
    get_user_by_id_repository,
)
from src.services.auth.exchange_github_code_service import (
    exchange_github_code_service,
)
from src.services.sync.get_github_sync_status_service import (
    get_github_sync_status_service,
)


def get_github_status_controller(session: Session, user_id: str, code: str) -> dict:
    token = ""
    if not code:
        user = get_user_by_id_repository(session, user_id)
        if user is None or not user.github_access_token:
            raise HTTPException(
                status_code=400,
                detail="GitHub authorization required",
            )
        token = decrypt_secret(user.github_access_token)
        if not user.github_access_token.startswith("enc:v1:"):
            user.github_access_token = encrypt_secret(token)
            session.add(user)
            session.commit()
    if code:
        token = exchange_github_code_service(code)
    return get_github_sync_status_service(token)
