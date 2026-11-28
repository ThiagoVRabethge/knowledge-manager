# Backend - Knowledge Manager

API REST em FastAPI para gerenciamento de conhecimento, usando SQLModel e Alembic.

## Desenvolvimento

```powershell
uv sync --group dev
Copy-Item .env.example .env
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000
```

SQLite é o banco padrão no desenvolvimento. O schema é controlado por migrações Alembic.

## Produção

Configure `ENVIRONMENT=production`, `DATABASE_URL` apontando para PostgreSQL e `SECRET_KEY`
com um segredo aleatório de pelo menos 32 caracteres. A aplicação rejeita configurações
de produção que usem SQLite ou a chave de desenvolvimento.

Execute as migrações antes de iniciar os workers:

```powershell
uv run alembic upgrade head
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Qualidade

```powershell
uv run ruff check src/
uv run ruff format --check src/
uv run pytest
```

Notas já seguem `src/routes`, `src/controllers`, `src/services`, `src/repositories` e
`src/schemas`, com um endpoint/função por arquivo. Configurações, engine e segurança
ficam em `src/infra`. Os demais domínios ainda estão em migração; os módulos antigos de
configuração, banco e notas mantêm aliases compatíveis.
Enquanto a migração continua, Ruff está aplicado à nova árvore `src/`.