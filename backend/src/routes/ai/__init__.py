from fastapi import APIRouter

from src.routes.ai.ai_chats_route import router as ai_chats_router
from src.routes.ai.generate_ai_route import router as generate_router

router = APIRouter()
router.include_router(ai_chats_router)
router.include_router(generate_router)
