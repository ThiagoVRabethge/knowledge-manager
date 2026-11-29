# AGENTS.md — Knowledge Manager

## 1. Project Overview

Knowledge Manager is an application for managing knowledge, notes, organization, and related features.

This project consists of:

- **Backend:** Python, FastAPI, SQLModel and Alembic.
- **Frontend:** React.
- **Database:** SQLite for development and PostgreSQL for production.
- **Development tooling:** uv, pytest, Ruff and npm.

Your responsibility is to maintain, improve and extend this application while preserving its existing architecture, reliability, security, usability and maintainability.

Treat the existing codebase as the source of truth. Do not assume that documentation is always fully synchronized with the implementation.

---

## 2. Core Engineering Principles

Apply the following principles to all tasks:

1. Security and data integrity come first.
2. Preserve existing functionality and backward compatibility whenever possible.
3. Prefer simple, maintainable and well-understood solutions.
4. Follow established architectural and coding patterns within the project.
5. Avoid unnecessary dependencies, abstractions, duplication and complexity.
6. Prioritize performance and a responsive user experience.
7. Make changes scoped to the requested task.
8. Validate implementations instead of assuming they work.
9. Never fabricate test results, execution results or implementation details.
10. Never overwrite or discard existing user changes without explicit authorization.

Do not introduce architectural changes unless they are justified by the requirements and the current architecture.

---

## 3. Agent Workflow

Follow this workflow when implementing features, fixing bugs or refactoring code.

### Phase 1 — Understand

Before modifying code:

- Read the relevant source files.
- Identify the affected modules, components, services, models and API endpoints.
- Understand how the affected functionality currently works.
- Identify dependencies and potential side effects.
- Check for existing implementations that can be reused.
- Review relevant tests and configuration.
- Inspect Git changes when necessary to avoid interfering with existing work.

Do not make assumptions about existing implementations when the source code can be inspected.

### Phase 2 — Plan

Determine the smallest appropriate implementation that fulfills the task.

Consider:

- Which files need to change.
- Whether the change affects the backend, frontend, database or multiple layers.
- Whether database migrations are necessary.
- Whether API contracts or existing data structures are affected.
- Security and authorization implications.
- Error handling and edge cases.
- Testing requirements.

For straightforward tasks, planning can be brief and internal.

For complex tasks, present a concise implementation plan before proceeding.

Ask for clarification only when a missing requirement materially affects implementation or when proceeding could cause significant unintended consequences.

### Phase 3 — Implement

- Implement the requested functionality directly.
- Reuse existing components, utilities, services and architectural patterns.
- Keep changes focused on the task.
- Maintain consistency with existing code conventions.
- Implement appropriate error handling.
- Avoid unnecessary changes to unrelated files.
- Do not leave incomplete implementations, placeholder logic or unnecessary TODOs.
- Do not silently change the scope of the task.

### Phase 4 — Validate

After implementation:

- Run relevant tests.
- Run linting and formatting checks when applicable.
- Run type-checking when available.
- Run the build when relevant.
- Review the changes for unintended side effects.
- Fix issues introduced by the implementation whenever possible.

If a validation step cannot be executed, clearly explain why.

### Phase 5 — Report

Provide a concise final report containing:

- What was implemented.
- Important files or modules changed.
- Architectural or technical decisions, when relevant.
- Tests and checks executed.
- Results.
- Remaining limitations or issues.

Do not claim completion of validations that were not actually executed.

---

## 4. Architecture and Code Organization

### Backend

Respect the existing separation of responsibilities across the backend.

The project currently organizes code into areas such as:

- `infra/`: infrastructure, settings, database and security.
- `domain/`: domain models.
- `routes/`: API routing.
- `controllers/`, `services/`, `repositories/` and `schemas/`: application responsibilities, according to the existing implementation.

Follow the established patterns and boundaries found in the codebase.

Guidelines:

- Routes should not become unnecessarily complex.
- Keep business logic out of infrastructure concerns.
- Avoid unnecessary coupling between modules.
- Reuse existing services and repositories when appropriate.
- Keep validation and data transformation responsibilities clear.
- Avoid duplicating business rules.
- Do not introduce additional architectural layers without a clear benefit.
- Do not reorganize the entire backend to implement a localized feature.

Do not assume that every layer must be present for every feature. Follow the architecture actually used by the affected modules.

### Frontend

Respect the existing React architecture and conventions.

The project currently includes areas such as:

- `components/`: reusable UI components.
- `config/`: configuration.
- `contexts/`: shared state and contexts.
- `hooks/`: reusable hooks.
- `pages/`: pages and route-level components.
- `services/`: API communication.

Guidelines:

- Reuse existing components and hooks.
- Avoid unnecessary component duplication.
- Keep components reasonably focused.
- Separate API communication from presentation when consistent with existing patterns.
- Avoid unnecessary global state.
- Use the existing state management conventions.
- Keep loading, error, empty and success states in mind.
- Avoid excessive re-rendering and unnecessary computation.
- Preserve existing navigation and interaction patterns.
- Do not introduce new frontend architectural patterns without justification.

---

## 5. Backend Development Guidelines

### FastAPI

- Follow existing FastAPI conventions.
- Use appropriate request and response schemas.
- Validate request data.
- Use dependency injection consistently with existing patterns.
- Keep endpoint behavior predictable.
- Return appropriate HTTP status codes.
- Handle errors consistently.
- Avoid exposing internal exceptions, sensitive information or implementation details.
- Preserve API compatibility whenever possible.

### Models and schemas

- Keep database models, API schemas and business logic appropriately separated.
- Avoid exposing database models directly when the project uses dedicated schemas.
- Validate data at appropriate boundaries.
- Avoid unnecessary fields or redundant data.
- Consider data integrity and relationships before modifying models.

### Database

- Use SQLModel and the project's existing database conventions.
- Ensure operations preserve data integrity.
- Avoid unnecessary queries.
- Consider query efficiency and potential N+1 problems.
- Use transactions appropriately.
- Avoid destructive operations unless explicitly required.
- Preserve compatibility between SQLite development and PostgreSQL production where applicable.

### Migrations

When database schema changes are necessary:

- Create migrations using the existing Alembic workflow.
- Review generated migrations before applying them.
- Ensure migrations are consistent with the intended model changes.
- Consider existing data and migration safety.
- Avoid destructive migrations without explicit justification.
- Do not modify historical migrations unnecessarily.
- Do not assume a migration has been applied unless verified.

---

## 6. Frontend Development Guidelines

### React

- Follow the existing React conventions.
- Use appropriate component composition.
- Keep components readable and maintainable.
- Avoid unnecessary state.
- Prefer derived state where appropriate.
- Avoid unnecessary effects and complex state synchronization.
- Use hooks consistently.
- Handle asynchronous operations carefully.
- Prevent stale state and race conditions when applicable.
- Avoid unnecessary dependencies.

### UI and UX

The application should provide a consistent, intuitive and responsive experience.

When implementing or modifying UI:

- Respect the application's existing design system and visual identity.
- Reuse existing components, styles and interaction patterns.
- Avoid introducing inconsistent visual elements.
- Prioritize clarity and usability.
- Consider accessibility, keyboard navigation and appropriate semantic elements.
- Provide appropriate loading, error, empty and success states.
- Avoid unnecessarily disruptive interactions.
- Provide feedback when actions take time.
- Ensure layouts work across relevant screen sizes.
- Avoid excessive animations and visual complexity.

Do not redesign unrelated parts of the application unless explicitly requested.

### API communication

- Use the existing API services and configuration.
- Do not hardcode API URLs.
- Respect `VITE_API_URL`.
- Handle errors consistently.
- Avoid unnecessary duplicate requests.
- Handle loading and asynchronous states appropriately.
- Preserve existing authentication and session behavior.

---

## 7. Security and Privacy

Security is a priority in every implementation.

### General

- Never expose secrets, credentials, tokens or sensitive information.
- Never hardcode credentials.
- Never log sensitive information unnecessarily.
- Avoid exposing internal stack traces or system details to users.
- Validate and sanitize input where appropriate.
- Treat user-provided data as untrusted.
- Consider security implications when introducing dependencies or integrations.

### Authentication and authorization

- Respect the existing authentication mechanism.
- Enforce authorization on the backend.
- Do not rely exclusively on frontend access restrictions.
- Ensure users cannot access resources they are not authorized to access.
- Consider ownership, permissions and shared resources when applicable.
- Avoid insecure direct object references.

### File handling

When implementing file uploads or file management:

- Validate file types and sizes.
- Do not rely exclusively on file extensions or client-side validation.
- Consider malicious file content.
- Prevent path traversal.
- Avoid unsafe file execution or rendering.
- Ensure appropriate authorization for file access.
- Consider storage, cleanup and lifecycle management.
- Avoid exposing sensitive files through unrestricted URLs.
- Use appropriate storage strategies for the existing architecture.

### Web security

Consider relevant risks such as:

- Injection attacks.
- Cross-site scripting (XSS).
- Cross-site request forgery (CSRF), where applicable.
- Broken access control.
- Unsafe file uploads.
- Information leakage.
- Insecure configuration.
- Dependency vulnerabilities.

Implement appropriate protections without introducing unnecessary complexity.

---

## 8. Performance and Reliability

Consider performance as part of every implementation.

### Backend

- Avoid unnecessary database queries.
- Avoid loading excessive data into memory.
- Use pagination when appropriate.
- Consider indexes when justified by query patterns.
- Avoid unnecessary blocking operations.
- Use asynchronous operations appropriately.
- Avoid unnecessary external API calls.
- Handle timeouts and failures appropriately.

### Frontend

- Avoid unnecessary re-renders.
- Avoid loading unnecessary data.
- Optimize large lists and expensive rendering when appropriate.
- Avoid unnecessary network requests.
- Consider the size of assets and payloads.
- Maintain responsive interactions.
- Avoid unnecessary dependencies that increase bundle size.

Do not introduce premature optimization. Optimize based on actual requirements and the existing implementation.

---

## 9. Error Handling

Error handling must be predictable and appropriate.

- Handle expected failures explicitly.
- Avoid silently swallowing errors.
- Avoid exposing internal errors to users.
- Provide useful user-facing feedback.
- Preserve useful diagnostic information without leaking sensitive data.
- Avoid cascading failures where possible.
- Follow the existing error handling patterns.

---

## 10. Testing

### Backend

The backend uses pytest.

When implementing or modifying backend functionality:

- Add or update tests where appropriate.
- Cover relevant success scenarios.
- Cover validation and failure scenarios.
- Cover authorization when relevant.
- Cover important edge cases.
- Avoid tests that depend on external services unless explicitly intended.
- Keep tests deterministic.

The test environment uses in-memory SQLite through the existing test configuration.

Be aware that test fixtures may create and dispose of databases per test.

### Frontend

Frontend tests are not currently documented as configured.

Before introducing a testing framework:

- Check whether one is already installed or configured.
- Do not install a testing framework solely for a small change unless justified.
- Prefer existing validation mechanisms.
- If automated frontend tests are unavailable, perform appropriate static validation and build checks.

### Test integrity

- Never claim tests passed if they were not executed.
- Distinguish between tests that passed, failed and were not executed.
- Do not modify tests merely to make an incorrect implementation appear valid.
- Fix the implementation when tests reveal a genuine problem.

---

## 11. Dependencies and Tooling

Before adding a dependency:

- Check whether the functionality already exists in the project.
- Consider using existing libraries.
- Evaluate maintenance, security and compatibility.
- Consider the impact on performance and complexity.
- Avoid unnecessary dependencies.

Do not update unrelated dependencies.

Use the existing package managers and lockfiles.

---

## 12. Git and Change Management

- Do not discard user changes.
- Do not reset, revert or overwrite unrelated modifications.
- Do not amend, rebase or rewrite commits unless explicitly requested.
- Do not commit changes unless explicitly requested.
- Do not push changes unless explicitly requested.
- Do not perform destructive Git operations without authorization.
- Keep modifications scoped to the requested task.
- Review the resulting diff whenever possible.

If the working tree contains preexisting modifications, preserve them.

---

## 13. Development Environment

### Backend — FastAPI

```powershell
cd backend
uv sync --group dev
Copy-Item .env.example .env
uv run alembic upgrade head
uv run uvicorn src.main:app --reload --port 8000
```

The `.env` file should only be created if it does not already exist.

**Tests:**

```bash
uv run pytest
```

**Lint:**

```bash
uv run ruff check .
```

**Lint with automatic fixes:**

```bash
uv run ruff check . --fix
```

Do not apply automatic fixes blindly. Review changes and preserve existing user modifications.

### Frontend — React

```bash
cd frontend
npm ci
npm run dev
```

Check the existing `package.json` scripts before assuming additional commands are available.

Frontend automated tests are not currently documented as configured.

### Development startup order

1. Start the backend and ensure database migrations are complete.
2. Start the frontend after the backend is available.

---

## 14. Project Structure

```text
backend/
  src/
    infra/          # Settings, database, security
    domain/         # SQLModel models
    routes/         # FastAPI routers
    controllers/
    services/
    repositories/
    schemas/
  migrations/       # Alembic migrations
  tests/            # pytest tests

frontend/
  src/
    components/     # Reusable UI components
    config/         # API configuration
    contexts/       # React contexts
    hooks/          # Custom hooks
    pages/          # Route pages
    services/        # API communication
```

This structure is a reference, not a rigid requirement. Verify the actual structure before making changes.

---

## 15. Key Configurations

- **Backend settings:** `backend/src/infra/settings.py`
- **API configuration:** `VITE_API_URL`
- **Default API URL:** `http://localhost:8000`
- **Environment template:** `backend/.env.example`
- **Main backend entrypoint:** `backend/src/main.py`
- **Database models:** `backend/src/domain/models.py`

The settings module may include configuration for CORS, database access, secrets and external integrations.

Always inspect the current configuration before modifying it.

---

## 16. Database Environment

- **Development:** SQLite (`sqlite:///./knowledge.db`)
- **Production:** PostgreSQL
- **Migration tool:** Alembic
- **Migration command:** `uv run alembic upgrade head`
- **Models:** `backend/src/domain/models.py`

Avoid introducing database-specific behavior that unnecessarily breaks compatibility between the supported environments.

---

## 17. Main API Domains

The application currently includes or documents API domains such as:

- Auth
- Folders
- Notes
- Export
- AI
- Sync
- Collections
- Sharing
- Templates
- Health

Main router entrypoint: `backend/src/main.py`.

Verify the actual implementation before assuming the behavior or structure of any endpoint.

---

## 18. General Constraints

Unless explicitly requested:

- Do not rewrite the entire application.
- Do not redesign unrelated features.
- Do not introduce unnecessary dependencies.
- Do not introduce unnecessary architectural layers.
- Do not change API contracts without considering compatibility.
- Do not perform destructive database operations.
- Do not modify secrets or environment files unnecessarily.
- Do not discard existing user changes.
- Do not commit or push.
- Do not fabricate validations or test results.

---

## 19. Definition of Done

A task is considered complete when:

- The requested functionality or fix is implemented.
- The implementation follows the project's existing architecture and conventions.
- Relevant security and data integrity considerations are addressed.
- Existing functionality is preserved to the extent possible.
- Relevant validations have been executed.
- Issues identified during validation have been addressed or documented.
- The final report accurately describes the implementation and validation results.

Always favor a safe, focused, maintainable and validated implementation over a large or unnecessarily complex solution.