from fastapi import APIRouter

from src.routes.collections.create_collection_item_route import (
    router as create_item_router,
)
from src.routes.collections.create_collection_route import router as create_router
from src.routes.collections.delete_collection_item_route import (
    router as delete_item_router,
)
from src.routes.collections.delete_collection_route import router as delete_router
from src.routes.collections.get_collection_route import router as get_router
from src.routes.collections.list_collection_items_route import (
    router as list_items_router,
)
from src.routes.collections.list_collections_route import router as list_router
from src.routes.collections.update_collection_item_route import (
    router as update_item_router,
)
from src.routes.collections.update_collection_route import router as update_router

router = APIRouter()
for endpoint_router in (
    create_router,
    list_router,
    get_router,
    update_router,
    delete_router,
    create_item_router,
    list_items_router,
    update_item_router,
    delete_item_router,
):
    router.include_router(endpoint_router)
