from fastapi import HTTPException
from sqlmodel import Session

from src.infra.security import decrypt_secret, encrypt_secret
from src.repositories.users.get_user_by_id_repository import (
    get_user_by_id_repository,
)
from src.services.sync.sync_to_github_service import sync_to_github_service


def sync_user_data_service(session: Session, user_id: str) -> dict:
    user = get_user_by_id_repository(session, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not user.github_access_token:
        return {"ok": False, "detail": "No GitHub access token configured"}
    token = decrypt_secret(user.github_access_token)
    if not user.github_access_token.startswith("enc:v1:"):
        user.github_access_token = encrypt_secret(token)
        session.add(user)
        session.commit()
    return sync_to_github_service(
        session,
        user_id,
        token,
    )
