import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from src.controllers.sync.sync_github_controller import sync_github_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("/github")
def sync_github_route(
    data: dict,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    access_token = data.get("access_token", "")
    code = data.get("code", "")
    if not access_token and not code:
        raise HTTPException(
            status_code=400,
            detail="GitHub access_token or code required",
        )
    try:
        return sync_github_controller(session, user.id, access_token, code)
    except HTTPException:
        raise
    except (requests.RequestException, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
