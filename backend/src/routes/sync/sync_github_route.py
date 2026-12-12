import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from src.controllers.sync.sync_github_controller import sync_github_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import create_oauth_state, get_current_user, verify_oauth_state

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("/github/oauth/state")
def create_sync_oauth_state(
    user: User = Depends(get_current_user),
) -> dict[str, str]:
    return {"state": create_oauth_state("sync", user.id)}


@router.post("/github")
def sync_github_route(
    data: dict,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    code = data.get("code", "")
    state = data.get("state", "")
    if not code:
        raise HTTPException(
            status_code=400,
            detail="GitHub OAuth code required",
        )
    if not state:
        raise HTTPException(status_code=400, detail="OAuth state required")
    verify_oauth_state(state, "sync", user.id)
    try:
        return sync_github_controller(session, user.id, code)
    except HTTPException:
        raise
    except (requests.RequestException, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
