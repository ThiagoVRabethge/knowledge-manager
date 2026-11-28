from sqlmodel import Session

from src.services.auth.exchange_github_code_service import (
    exchange_github_code_service,
)
from src.services.sync.set_github_token_service import set_github_token_service
from src.services.sync.sync_to_github_service import sync_to_github_service


def sync_github_controller(
    session: Session, user_id: str, access_token: str, code: str
) -> dict:
    token = access_token or exchange_github_code_service(code)
    set_github_token_service(session, user_id, token)
    return sync_to_github_service(session, user_id, token)
