from fastapi import APIRouter, Depends, HTTPException, Response
from sqlmodel import Session

from src.controllers.auth.github_login_controller import github_login_controller
from src.infra.database import get_session
from src.infra.security import create_oauth_state, verify_oauth_state
from src.infra.settings import settings

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/oauth/state")
def create_login_oauth_state(data: dict) -> dict[str, str]:
    if data.get("purpose") != "login":
        raise HTTPException(status_code=400, detail="Invalid OAuth purpose")
    return {"state": create_oauth_state("login")}


@router.post("/github")
def github_login(
    data: dict,
    response: Response,
    session: Session = Depends(get_session),
):
    state = data.get("state", "")
    if not state:
        raise HTTPException(status_code=400, detail="OAuth state required")
    verify_oauth_state(state, "login")
    token = github_login_controller(session, data.get("code", ""))
    response.set_cookie(
        key=settings.cookie_name,
        value=token.access_token,
        max_age=settings.access_token_expire_minutes * 60,
        path="/",
        httponly=settings.cookie_httponly,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        domain=settings.cookie_domain,
    )
    return {"ok": True}
