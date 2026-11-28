from fastapi import APIRouter

from src.routes.sync.get_github_status_route import router as status_router
from src.routes.sync.sync_github_auto_route import router as auto_router
from src.routes.sync.sync_github_route import router as sync_router

router = APIRouter()
for endpoint_router in (sync_router, auto_router, status_router):
    router.include_router(endpoint_router)
