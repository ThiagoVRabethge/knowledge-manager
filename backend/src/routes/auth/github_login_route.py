from fastapi import APIRouter, Depends, HTTPException, Response
from sqlmodel import Session

from src.controllers.auth.github_login_controller import github_login_controller
from src.infra.database import get_session
from src.infra.security import create_oauth_state, verify_oauth_state
from src.schemas.auth.token_schema import Token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/oauth/state")
def create_login_oauth_state(data: dict) -> dict[str, str]:
    if data.get("purpose") != "login":
        raise HTTPException(status_code=400, detail="Invalid OAuth purpose")
    return {"state": create_oauth_state("login")}


@router.post("/github", response_model=Token)
def github_login(
    data: dict,
    response: Response,
    session: Session = Depends(get_session),
) -> Token:
    state = data.get("state", "")
    if not state:
        raise HTTPException(status_code=400, detail="OAuth state required")
    verify_oauth_state(state, "login")
    token = github_login_controller(session, data.get("code", ""))
    response.headers["Cache-Control"] = "no-store"
    return token
