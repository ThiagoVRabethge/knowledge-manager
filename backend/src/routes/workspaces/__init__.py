from fastapi import APIRouter

from src.routes.workspaces.create_workspace_route import router as create_router
from src.routes.workspaces.delete_workspace_route import router as delete_router
from src.routes.workspaces.list_workspaces_route import router as list_router
from src.routes.workspaces.update_workspace_route import router as update_router

router = APIRouter()
for endpoint_router in (create_router, list_router, update_router, delete_router):
    router.include_router(endpoint_router)
