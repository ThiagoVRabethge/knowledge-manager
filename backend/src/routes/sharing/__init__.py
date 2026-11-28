from fastapi import APIRouter

from src.routes.sharing.create_shared_note_route import router as share_router

router = APIRouter()
router.include_router(share_router)
