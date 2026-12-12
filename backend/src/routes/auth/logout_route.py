from fastapi import APIRouter, Depends, Response
from sqlmodel import Session

from src.controllers.auth.logout_controller import logout_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.infra.settings import settings

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/logout")
def logout(
    response: Response,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    user.github_access_token = None
    session.add(user)
    session.commit()
    response.delete_cookie(
        key=settings.cookie_name,
        path="/",
        secure=settings.cookie_secure,
        httponly=settings.cookie_httponly,
        samesite=settings.cookie_samesite,
        domain=settings.cookie_domain,
    )
    return logout_controller()
