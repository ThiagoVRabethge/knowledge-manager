import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from src.controllers.sync.get_github_status_controller import (
    get_github_status_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user

router = APIRouter(prefix="/sync", tags=["sync"])


@router.get("/github/status")
def get_github_status_route(
    access_token: str = "",
    code: str = "",
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    try:
        return get_github_status_controller(session, user.id, access_token, code)
    except HTTPException:
        raise
    except (requests.RequestException, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
