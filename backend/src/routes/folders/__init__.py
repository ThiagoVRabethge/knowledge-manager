from fastapi import APIRouter

from src.routes.folders.create_folder_route import router as create_router
from src.routes.folders.delete_folder_route import router as delete_router
from src.routes.folders.get_folder_route import router as get_router
from src.routes.folders.get_folder_tree_route import router as tree_router
from src.routes.folders.list_folders_route import router as list_router
from src.routes.folders.update_folder_route import router as update_router

router = APIRouter()
for endpoint_router in (
    create_router,
    list_router,
    tree_router,
    get_router,
    update_router,
    delete_router,
):
    router.include_router(endpoint_router)
