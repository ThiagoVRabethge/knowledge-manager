# Backend - Sapien

API REST em FastAPI para gerenciamento de conhecimento, usando SQLModel e Alembic.

## Desenvolvimento

```powershell
uv sync --group dev
Copy-Item .env.example .env
uv run alembic upgrade head
uv run uvicorn src.main:app --reload --port 8000
```

SQLite é o banco padrão no desenvolvimento. O schema é controlado por migrações Alembic.

## Produção

Configure `ENVIRONMENT=production`, `DATABASE_URL` apontando para PostgreSQL e `SECRET_KEY`
com um segredo aleatório de pelo menos 32 caracteres. A aplicação rejeita configurações
de produção que usem SQLite ou a chave de desenvolvimento.

Execute as migrações antes de iniciar os workers:

```powershell
uv run alembic upgrade head
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000
```

## Qualidade

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Todos os domínios seguem `src/routes`, `src/controllers`, `src/services`,
`src/repositories` e `src/schemas`, com um endpoint e uma função de caso de uso por
arquivo. Modelos SQLModel vivem em `src/domain/models.py`; configurações, engine,
sessões e segurança ficam em `src/infra`. Routers e casos de uso antigos não são mais
usados. `app.main:app` permanece como import de compatibilidade; novos comandos devem
apontar para `src.main:app`. A revisão inicial Alembic declara explicitamente as tabelas,
restrições e índices dos modelos para SQLite e PostgreSQL.

A autenticação de usuários é feita pelo OAuth do GitHub (`POST /auth/github`); não há
registro ou login por senha. Configure `GITHUB_CLIENT_ID` e `GITHUB_CLIENT_SECRET`
para habilitar a troca do código OAuth.

`GET /workspaces` lista os espaços de trabalho e cria `Meu espaço de trabalho` para
contas sem nenhum. Use `POST /workspaces` para criar, `PATCH /workspaces/{id}` para
renomear e `DELETE /workspaces/{id}` para excluir um espaço de trabalho. A exclusão
remove permanentemente seus dados e não é permitida para o último espaço do usuário.
Requisições de conteúdo selecionam o espaço com o cabeçalho `X-Workspace-ID`; sem ele,
a API usa o espaço mais antigo do usuário.