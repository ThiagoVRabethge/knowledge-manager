# AGENTS.md - Knowledge Manager

## Development Setup

### Backend (FastAPI)

```bash
cd backend
uv sync --group dev                    # Install dependencies
Copy-Item .env.example .env            # Create .env if it doesn't exist
uv run alembic upgrade head            # Run migrations (SQLite dev)
uv run uvicorn src.main:app --reload --port 8000  # Start dev server
```

**Test command:** `uv run pytest`

**Lint/format:** `uv run ruff check .` (auto-fix: `uv run ruff check . --fix`)

### Frontend (React)

```bash
cd frontend
npm ci                                 # Install dependencies
npm run dev                            # Start dev server
```

**No tests configured for frontend.**

## Run Order (dev workflow)

1. Backend first: database migrations must complete before frontend API calls work
2. Frontend can start after backend is running

## Project Structure

```
backend/
  src/
    infra/      # Settings, database, security
    domain/     # SQLModel models
    routes/     # FastAPI routers (separate file per domain)
    controllers/, services/, repositories/, schemas/
  migrations/   # Alembic migrations
  tests/        # pytest tests

frontend/
  src/
    components/    # Reusable React components
    config/        # API_URL configuration
    contexts/      # React contexts (AuthContext)
    hooks/         # Custom hooks
    pages/         # Route pages
    services/      # HTTP API calls
```

## Key Configs

- **Backend settings:** `backend/src/infra/settings.py` (CORS, database_url, secret_key, gemini_api_key)
- **Default API URL:** `http://localhost:8000` (override via `VITE_API_URL` env var)
- **.env template:** Copy `backend/.env.example` if missing (contains defaults for development)

## Database

- **Development:** SQLite (`sqlite:///./knowledge.db`)
- **Production:** PostgreSQL (`postgresql://...`)
- **Migration command:** `uv run alembic upgrade head`
- **Models:** `backend/src/domain/models.py`

## Testing Gotchas

- Tests use in-memory SQLite (`:memory:`) via conftest.py
- Each test gets a fresh database (created/drop per function)
- `uv run pytest` runs all tests; no frontend test runner configured

## API Endpoints

Main router entrypoint: `backend/src/main.py`
Routes: auth, folders, notes, export, ai, sync, collections, sharing, templates, health