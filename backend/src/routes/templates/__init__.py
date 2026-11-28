from fastapi import APIRouter

from src.routes.templates.create_template_route import router as create_router
from src.routes.templates.delete_template_route import router as delete_router
from src.routes.templates.get_template_route import router as get_router
from src.routes.templates.list_templates_route import router as list_router
from src.routes.templates.update_template_route import router as update_router

router = APIRouter()
for endpoint_router in (
    create_router,
    list_router,
    get_router,
    update_router,
    delete_router,
):
    router.include_router(endpoint_router)
