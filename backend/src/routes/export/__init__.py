from fastapi import APIRouter

from src.routes.export.export_markdown_route import router as export_router

router = APIRouter()
router.include_router(export_router)
