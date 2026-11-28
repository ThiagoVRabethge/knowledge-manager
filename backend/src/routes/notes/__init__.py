from fastapi import APIRouter

from src.routes.notes.create_note_route import router as create_note_router
from src.routes.notes.delete_note_route import router as delete_note_router
from src.routes.notes.get_note_backlinks_route import (
    router as get_note_backlinks_router,
)
from src.routes.notes.get_note_by_id_route import router as get_note_by_id_router
from src.routes.notes.get_note_links_route import router as get_note_links_router
from src.routes.notes.get_notes_route import router as get_notes_router
from src.routes.notes.search_notes_route import router as search_notes_router
from src.routes.notes.update_note_route import router as update_note_router

router = APIRouter()

for notes_router in (
    create_note_router,
    get_notes_router,
    search_notes_router,
    get_note_by_id_router,
    update_note_router,
    delete_note_router,
    get_note_links_router,
    get_note_backlinks_router,
):
    router.include_router(notes_router)
