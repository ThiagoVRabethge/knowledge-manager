from fastapi import APIRouter, Response

from src.controllers.auth.logout_controller import logout_controller
from src.infra.settings import settings

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key=settings.cookie_name)
    return logout_controller()
