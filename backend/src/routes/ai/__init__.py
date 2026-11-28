from fastapi import APIRouter

from src.routes.ai.generate_ai_route import router as generate_router

router = APIRouter()
router.include_router(generate_router)
