from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.infra.rate_limit import rate_limit_mutating_requests
from src.infra.settings import settings
from src.infra.workspace_context import get_current_workspace
from src.routes.ai import router as ai_router
from src.routes.auth import router as auth_router
from src.routes.collections import router as collections_router
from src.routes.export import router as export_router
from src.routes.folders import router as folders_router
from src.routes.health_route import router as health_router
from src.routes.notes import router as notes_router
from src.routes.sharing import router as sharing_router
from src.routes.sync import router as sync_router
from src.routes.templates import router as templates_router
from src.routes.workspaces import router as workspaces_router

app = FastAPI(title="Sapien API", version="2.3.0")

app.middleware("http")(rate_limit_mutating_requests)


@app.middleware("http")
async def validate_mutating_request_origin(request: Request, call_next):
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        origin = request.headers.get("origin")
        authorization = request.headers.get("authorization")
        if origin and origin not in settings.cors_origins_list:
            return JSONResponse(
                status_code=403,
                content={"detail": "Origin not allowed"},
            )
        if (
            request.cookies.get(settings.cookie_name)
            and not authorization
            and origin
            and origin not in settings.cors_origins_list
        ):
            return JSONResponse(
                status_code=403,
                content={"detail": "Origin not allowed"},
            )
    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in (
    auth_router,
    health_router,
):
    app.include_router(router)

for router in (
    folders_router,
    notes_router,
    export_router,
    ai_router,
    sync_router,
    collections_router,
    sharing_router,
    templates_router,
):
    app.include_router(router, dependencies=[Depends(get_current_workspace)])

app.include_router(workspaces_router)
