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
Em produção, `COOKIE_SAMESITE` assume `none` para permitir autenticação entre sites
(frontend e API em domínios distintos); isso exige `COOKIE_SECURE=true`, também
validado pela aplicação. Um valor explicitamente configurado continua sendo respeitado.
Configure `CORS_ORIGINS` com a origem HTTPS exata do frontend.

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
`GET /auth/me` retorna as preferências da conta e `PATCH /auth/theme` salva o tema
pessoal (nome, fonte e cores de destaque, fundo, superfícies e texto).

`GET /workspaces` lista os espaços de trabalho e cria `Meu espaço de trabalho` para
contas sem nenhum. Use `POST /workspaces` para criar, `PATCH /workspaces/{id}` para
renomear e `DELETE /workspaces/{id}` para excluir um espaço de trabalho. A exclusão
remove permanentemente seus dados e não é permitida para o último espaço do usuário.
Requisições de conteúdo selecionam o espaço com o cabeçalho `X-Workspace-ID`; sem ele,
a API usa o espaço mais antigo do usuário.

## Chats com IA

Configure `GEMINI_API_KEYS` com uma ou mais chaves da Google AI Studio, separadas por
vírgula, para habilitar o assistente. Migre a chave antiga de `GEMINI_API_KEY` para
essa variável, mesmo que tenha apenas uma. As chaves devem permanecer privadas e não
devem ser publicadas no repositório. Os modelos disponíveis no plano gratuito são
usados nesta ordem:
`gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite` e
`gemini-3.1-flash-lite` ([preços e disponibilidade](https://ai.google.dev/gemini-api/docs/pricing)).
Em erros de timeout/conexão, limite de requisições, chave inválida ou modelo
indisponível, a API tenta as próximas combinações de modelo e chave. Não é necessário
configurar um modelo.
`GET /ai/chats` lista as conversas do espaço selecionado; `POST /ai/chats` cria uma
conversa; `GET /ai/chats/{id}` carrega suas mensagens; `POST /ai/chats/{id}/messages`
recebe `{ "content": "..." }`; e `DELETE /ai/chats/{id}` remove a conversa.

Conversas e mensagens pertencem ao usuário e ao workspace definidos pela autenticação e
pelo cabeçalho `X-Workspace-ID`. Ao responder, o assistente recebe a estrutura de pastas
e títulos das notas desse workspace, além do conteúdo das notas mais relevantes e do
histórico recente da conversa. Uma falha do provedor é retornada como erro e não grava
uma mensagem sem resposta.

As respostas são apenas texto: o modelo não executa nem propõe alterações no workspace.
Na interface, o usuário pode escolher “Salvar como nota” abaixo de uma resposta, editar
o título, selecionar uma pasta ou a raiz do espaço e confirmar a criação. A nota é salva
com o Markdown da resposta. O endpoint
`POST /ai/chats/{chat_id}/messages/{message_id}/save-as-note` também aceita um caminho
relativo à raiz em `new_path`; os segmentos existentes são reutilizados e os ausentes
são criados. IDs em `backlink_note_ids` recebem a referência `[[título da nova nota]]`.
A criação das pastas, da nota e dos backlinks acontece em uma única transação.