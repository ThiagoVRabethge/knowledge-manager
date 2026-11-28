from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.interfaces import (
    ai,
    auth,
    collections,
    export,
    folders,
    share,
    sync,
    templates,
)
from src.infra.settings import settings
from src.routes.notes import router as notes_router

app = FastAPI(title="Knowledge Manager", version="2.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)

app.include_router(folders.router)

app.include_router(notes_router)

app.include_router(export.router)

app.include_router(ai.router)

app.include_router(sync.router)

app.include_router(collections.router)

app.include_router(share.router)

app.include_router(templates.router)


@app.get("/health")
def health():
    return {"status": "ok"}
