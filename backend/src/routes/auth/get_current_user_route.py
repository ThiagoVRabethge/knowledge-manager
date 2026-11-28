from fastapi import APIRouter, Depends

from src.controllers.auth.get_current_user_controller import (
    get_current_user_controller,
)
from src.domain.models import User
from src.infra.security import get_current_user
from src.schemas.auth.user_read_schema import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/me", response_model=UserRead)
def get_current_user_route(user: User = Depends(get_current_user)):
    return get_current_user_controller(user)
