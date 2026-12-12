# Sapien

Sapien é uma aplicação full stack para organizar conhecimento pessoal em workspaces, pastas, notas, coleções e templates. O projeto combina uma API REST em FastAPI com um frontend React/PWA e oferece autenticação via GitHub, sincronização com GitHub, exportação, compartilhamento, links wiki e assistência por IA.

## Funcionalidades

- Workspaces com isolamento de dados e limite para excluir o último espaço do usuário.
- Notas em Markdown, com pastas, coleções, templates e links wiki.
- Upload e gerenciamento de imagens em notas.
- Chat com IA para consultar o contexto do workspace e salvar respostas como notas.
- Temas pessoais para nome, fonte, cores de destaque, fundo, superfícies e texto.
- Autenticação GitHub OAuth e Bearer token no navegador.
- Sincronização com GitHub, exportação de conteúdo e compartilhamento de itens.
- Interface responsiva com suporte a PWA e instalação no dispositivo.

## Stack

### Frontend

- React 18
- Vite 8
- React Router 7
- Bootstrap 5
- React Markdown e remark-gfm
- Lucide React

### Backend

- Python 3.11+
- FastAPI
- SQLModel e SQLAlchemy
- Alembic
- SQLite em desenvolvimento
- PostgreSQL em produção
- Pydantic Settings
- Google Gemini API
- GitHub OAuth

## Estrutura do projeto

```text
knowledge-manager/
├── backend/
│   ├── migrations/        # Revisões Alembic
│   ├── src/
│   │   ├── routes/        # Definição dos endpoints HTTP
│   │   ├── controllers/   # Coordenação entre HTTP e casos de uso
│   │   ├── services/      # Casos de uso
│   │   ├── repositories/  # Acesso a dados
│   │   ├── schemas/       # Contratos e validação de entrada/saída
│   │   ├── domain/        # Modelos SQLModel
│   │   └── infra/         # Banco, configurações, segurança e contexto
│   └── tests/             # Testes de API e domínio
└── frontend/
    ├── public/            # Manifesto PWA e ícones
    └── src/
        ├── components/
        ├── config/
        ├── contexts/
        ├── hooks/
        ├── lib/
        ├── pages/
        └── services/
```

Os modelos SQLModel ficam em `backend/src/domain/models.py`. A configuração, o engine, as sessões e a segurança ficam em `backend/src/infra`. Novos comandos da API devem usar `src.main:app`; `app.main:app` permanece como import compatível.

## Pré-requisitos

- Python 3.11 ou superior
- [uv](https://docs.astral.sh/uv/)
- Node.js e npm
- PostgreSQL para executar o ambiente de produção

## Configuração local

### 1. Backend

Entre na pasta do backend e copie o arquivo de exemplo:

```powershell
cd backend
uv sync --group dev
Copy-Item .env.example .env
```

Edite `backend/.env` conforme necessário. Para o desenvolvimento básico, o SQLite já está configurado.

Execute as migrações e inicie a API:

```powershell
uv run alembic upgrade head
uv run uvicorn src.main:app --reload --port 8000
```

A documentação interativa estará disponível em `http://localhost:8000/docs`.

### 2. Frontend

Em outro terminal:

```powershell
cd frontend
npm install
npm run dev
```

O frontend inicia em `http://localhost:5173` por padrão e usa `http://localhost:8000` como API quando `VITE_API_URL` não está configurada.

Crie `frontend/.env` apenas quando precisar substituir o endereço da API ou o GitHub Client ID do frontend:

```dotenv
VITE_API_URL=http://localhost:8000
VITE_GITHUB_CLIENT_ID=seu-github-client-id
```

O Client ID é uma configuração pública do frontend. Chaves e segredos privados devem ser definidos somente no backend.

## Variáveis de ambiente

| Variável | Local | Descrição |
|---|---|---|
| `ENVIRONMENT` | Backend | `development`, `test` ou `production` |
| `DATABASE_URL` | Backend | SQLite no desenvolvimento; PostgreSQL na produção |
| `SECRET_KEY` | Backend | Chave JWT de pelo menos 32 caracteres |
| `ALGORITHM` | Backend | Algoritmo JWT; padrão `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Backend | Validade do token; padrão `10080` minutos |
| `GEMINI_API_KEYS` | Backend | Uma ou mais chaves da Google AI Studio, separadas por vírgula |
| `CORS_ORIGINS` | Backend | Origens autorizadas, separadas por vírgula |
| `GITHUB_CLIENT_ID` | Backend | Client ID do OAuth do GitHub |
| `GITHUB_CLIENT_SECRET` | Backend | Client Secret do OAuth do GitHub |
| `VITE_API_URL` | Frontend | URL pública da API |
| `VITE_GITHUB_CLIENT_ID` | Frontend | Client ID público para iniciar o OAuth |

Não coloque `GEMINI_API_KEYS`, `GITHUB_CLIENT_SECRET`, `SECRET_KEY` ou outros segredos em arquivos versionados ou em variáveis `VITE_*`.

## Autenticação e workspaces

A autenticação usa OAuth do GitHub. O frontend recebe um token Bearer e o mantém em `sessionStorage`; o token é enviado no cabeçalho `Authorization` e expira ao fechar a aba.

Cada workspace pertence ao usuário autenticado. Requisições de conteúdo selecionam o workspace pelo cabeçalho `X-Workspace-ID`. Sem esse cabeçalho, a API usa o workspace mais antigo da conta.

## Chats com IA

Configure `GEMINI_API_KEYS` no backend. Ao receber uma mensagem, a API tenta combinações disponíveis de modelo e chave em caso de timeout, limite de requisições, chave inválida ou modelo indisponível.

As conversas são isoladas por usuário e workspace. A IA recebe a estrutura de títulos e pastas do workspace, conteúdo das notas relevantes e o histórico recente da conversa. Ela responde apenas com texto; alterações no workspace não são executadas diretamente pela IA.

O usuário pode salvar uma resposta como Markdown em uma pasta escolhida ou criar a nota em outra ferramenta disponível na interface.

## Banco de dados e migrações

No desenvolvimento, o banco padrão é SQLite em `backend/knowledge.db`. O esquema é versionado pelas migrações Alembic em `backend/migrations/versions`.

Criar uma nova migração:

```powershell
cd backend
uv run alembic revision --autogenerate -m "descricao-da-mudanca"
uv run alembic upgrade head
```

Na produção, use PostgreSQL e execute as migrações antes de iniciar os workers.

## Qualidade e testes

Backend:

```powershell
cd backend
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Frontend:

```powershell
cd frontend
npm run build
```

Os testes do backend cobrem autenticação, workspace, pastas, notas, coleções, templates, imagens, temas, sincronização, links wiki e chats com IA.

## Produção

Configure:

- `ENVIRONMENT=production`
- `DATABASE_URL` com uma conexão PostgreSQL
- `SECRET_KEY` aleatória e com pelo menos 32 caracteres
- `CORS_ORIGINS` com as origens HTTPS exatas do frontend
- `GITHUB_CLIENT_ID` e `GITHUB_CLIENT_SECRET`
- `GEMINI_API_KEYS`, quando o chat com IA estiver habilitado
- `VITE_API_URL` e `VITE_GITHUB_CLIENT_ID` durante o build do frontend

Antes de iniciar a API:

```powershell
cd backend
uv run alembic upgrade head
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000
```

Gere o frontend:

```powershell
cd frontend
npm run build
```

O diretório `frontend/dist` pode ser publicado em um servidor estático configurado para redirecionar rotas do React para `index.html`.