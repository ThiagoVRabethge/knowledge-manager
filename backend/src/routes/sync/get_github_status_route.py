import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from src.controllers.sync.get_github_status_controller import (
    get_github_status_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user, verify_oauth_state

router = APIRouter(prefix="/sync", tags=["sync"])


@router.get("/github/status")
def get_github_status_route(
    code: str = "",
    state: str = "",
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    if code:
        if not state:
            raise HTTPException(status_code=400, detail="OAuth state required")
        verify_oauth_state(state, "sync", user.id)
    try:
        return get_github_status_controller(session, user.id, code)
    except HTTPException:
        raise
    except (requests.RequestException, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
