# Sapien

Gerenciador de conhecimento minimalista em Markdown, inspirado no design da Apple.

## Tecnologias

- **Backend**: FastAPI + SQLModel + Alembic; SQLite em desenvolvimento e PostgreSQL em produção
- **Backend tooling**: uv + Ruff
- **Frontend**: React 18 + Bootstrap 5, com interface minimalista em preto e branco

## Funcionalidades

- ✅ Criar, editar e excluir notas em Markdown
- ✅ Criar pastas aninhadas para organizar notas
- ✅ Criar espaços de trabalho independentes para separar notas, pastas, coleções e templates
- ✅ Wiki-links com sintaxe `[[Título da Nota]]`
- ✅ Backlinks automáticos (quem referencia esta nota)
- ✅ Busca full-text em tempo real
- ✅ Tema claro/escuro
- ✅ Auto-save a cada 2 segundos
- ✅ Exportar todas as notas como `.md` em ZIP
- ✅ Design minimalista inspirado na Apple

## Estrutura

```
knowledge-manager/
├── backend/
│   ├── src/
│   │   ├── infra/          # Settings, engine, sessões e segurança
│   │   ├── domain/         # Modelos SQLModel
│   │   ├── routes/         # Rotas separadas por domínio e endpoint
│   │   ├── controllers/
│   │   ├── services/
│   │   ├── repositories/
│   │   └── schemas/
│   ├── migrations/         # Histórico Alembic
│   └── pyproject.toml      # Dependências e ferramentas via uv
└── frontend/
    ├── src/
    │   ├── components/     # Componentes Bootstrap reutilizáveis
    │   ├── config/         # Configuração da API
    │   ├── contexts/
    │   ├── hooks/
    │   ├── pages/
    │   └── services/       # Chamadas HTTP compartilhadas
    ├── package.json
    └── ...
```

## Instalação e Execução

### 1. Backend

```bash
cd backend
uv sync --group dev
Copy-Item .env.example .env
uv run alembic upgrade head
uv run uvicorn src.main:app --reload --port 8000
```

O backend estará disponível em `http://localhost:8000`.

### 2. Frontend

Em outro terminal:

```bash
cd frontend
npm ci
npm run dev
```

O frontend estará disponível em `http://localhost:5173`.

## Uso

- Crie um espaço de trabalho pelo botão `+` ao lado do seletor; cada espaço mantém seus próprios dados
- Crie pastas e notas pelo menu lateral
- Use `[[Título da Nota]]` para criar links entre notas
- Alterne entre edição e visualização com os botões no topo
- Exporte seu conhecimento com o botão de download no canto superior esquerdo
- Alterne tema claro/escuro com o botão de lua/sol