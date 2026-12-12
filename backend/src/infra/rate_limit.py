from datetime import UTC, datetime, timedelta

from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy import delete
from sqlmodel import Session, select

from src.domain.models import RateLimitHit
from src.infra.database import engine, get_session

WINDOW_SECONDS = 60
LIMITS = (
    ("/auth/github", 20),
    ("/auth/logout", 30),
    ("/ai/chats/", 60),
    ("/sync/github", 30),
    ("/notes/", 60),
)


async def rate_limit_mutating_requests(request: Request, call_next):
    if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
        return await call_next(request)

    limit = next(
        (
            configured_limit
            for path_prefix, configured_limit in LIMITS
            if request.url.path.startswith(path_prefix)
        ),
        None,
    )
    if limit is None:
        return await call_next(request)

    client_ip = request.client.host if request.client else "unknown"
    key = f"{client_ip}:{request.url.path}"
    cutoff = datetime.now(UTC) - timedelta(seconds=WINDOW_SECONDS)
    override = request.app.dependency_overrides.get(get_session)
    if override:
        session_generator = override()
        session = next(session_generator)
        owns_session = False
    else:
        session = Session(engine)
        owns_session = True

    try:
        session.exec(delete(RateLimitHit).where(RateLimitHit.created_at < cutoff))
        count = len(
            session.exec(
                select(RateLimitHit).where(
                    RateLimitHit.key == key,
                    RateLimitHit.created_at >= cutoff,
                )
            ).all()
        )
        if count >= limit:
            session.commit()
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests"},
            )
        session.add(RateLimitHit(key=key))
        session.commit()
    finally:
        if owns_session:
            session.close()
        else:
            session_generator.close()
    return await call_next(request)
