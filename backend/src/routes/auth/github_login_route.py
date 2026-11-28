from fastapi import APIRouter, Depends, Response
from sqlmodel import Session

from src.controllers.auth.github_login_controller import github_login_controller
from src.infra.database import get_session
from src.infra.settings import settings
from src.schemas.auth.token_schema import Token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/github", response_model=Token)
def github_login(
    data: dict,
    response: Response,
    session: Session = Depends(get_session),
):
    token = github_login_controller(session, data.get("code", ""))
    response.set_cookie(
        key=settings.cookie_name,
        value=token.access_token,
        max_age=settings.access_token_expire_minutes * 60,
        httponly=settings.cookie_httponly,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        domain=settings.cookie_domain,
    )
    return token
