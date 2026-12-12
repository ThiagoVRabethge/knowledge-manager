from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.auth.logout_controller import logout_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/logout")
def logout(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    user.github_access_token = None
    session.add(user)
    session.commit()
    return logout_controller()
