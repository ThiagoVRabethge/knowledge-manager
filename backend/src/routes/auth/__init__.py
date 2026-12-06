from fastapi import APIRouter

from src.routes.auth.get_current_user_route import router as get_current_user_router
from src.routes.auth.github_login_route import router as github_login_router
from src.routes.auth.logout_route import router as logout_router
from src.routes.auth.update_user_theme_route import router as update_user_theme_router

router = APIRouter()
for endpoint_router in (
    github_login_router,
    get_current_user_router,
    update_user_theme_router,
    logout_router,
):
    router.include_router(endpoint_router)
