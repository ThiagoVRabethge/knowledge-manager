import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from src.controllers.sync.sync_github_auto_controller import (
    sync_github_auto_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("/github/auto")
def sync_github_auto_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    try:
        return sync_github_auto_controller(session, user.id)
    except HTTPException:
        raise
    except requests.RequestException as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
