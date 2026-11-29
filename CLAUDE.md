# CLAUDE.md

Instructions for Claude Code in this repository. The Claribrick platform replaces `docs/prd.md`, `docs/infrastructure.md` and `styles/tokens.css`
with the ones of your project: read them before you build anything.

## Stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, Argon2id (argon2-cffi), uv for dependencies.
- **Frontend:** React 18, TypeScript, Vite, React Router 6, Vitest, ESLint, Prettier. The production build is a static bundle the backend serves.
- **Tokens:** `styles/tokens.css` (Material Design 3 variables). The interface uses only these variables.
- **Run:** Docker Compose. **CI:** GitHub Actions. **Staging:** Google Cloud Run through Workload Identity Federation.

## Structure

```
backend/app/api        routes (one file per area; paths are written in full, e.g. "/api/health")
backend/app/core       settings, logging, errors, security, rate limit, middleware
backend/app/db         engine and session
backend/app/models     SQLAlchemy models (import new ones in models/__init__.py)
backend/app/services   business logic; routes stay thin
backend/alembic        migrations (versions/0001_..., 0002_...)
backend/tests          pytest on a real PostgreSQL
frontend/src           api (client), auth, components, pages, theme, test
styles/tokens.css      the design tokens
docs/                  api-contract.yaml, prd.md, infrastructure.md
scripts/               lint.sh, format.sh, test.sh, check-contract.sh
```

## Conventions

- **Names:** Python `snake_case` (classes `PascalCase`), tables plural `snake_case`, TypeScript `camelCase`, components `PascalCase.tsx`, one component per file.
- **Layers:** routes (`api`) validate input and call a service; services hold the rules and talk to the database through a SQLAlchemy `Session`;
  models hold no logic. The frontend talks to the backend only through `src/api/client.ts`.
- **Errors:** every error is `application/problem+json` `{type, title, status, code, detail}`. Raise `ProblemError(status, code, detail)` (`app/core/errors.py`);
  never return an ad-hoc error body. The frontend reads `ApiError.code`. Never put a submitted value (a password) into `detail` or a log.
- **Secrets:** never in the repository. Settings come from environment variables (`app/core/config.py`, listed in `.env.example`).
- **Auth:** protect an endpoint by role with `Depends(require_role("admin"))` (`app/api/deps.py`); a signed-in user is `Depends(current_user)`.
  Sessions are server-side (table `sessions`), cookie HttpOnly, Secure, SameSite=Lax, 8 hours of inactivity.
- **Migrations:** change a model, then `cd backend && uv run alembic revision --autogenerate -m "what changed"`, read the file, give it the next number as
  its revision id (`0002`), commit it with the model. Never edit a migration that was already applied somewhere. The container applies them at start.
- **Interface:** use only `var(--md-sys-color-*)`, `var(--md-sys-typescale-*)`, `var(--md-sys-shape-*)`. No colour literal in a `.tsx` or `.css` file (ESLint and the
  platform check fail on it). Support light, dark and system themes (`data-theme` on `<html>`).
- **Tests:** a change comes with a test. Backend tests use the real database (`scripts/test.sh` starts it).
- **Dependencies:** pinned by `backend/uv.lock` and `frontend/package-lock.json`; commit the lock file with the change.
- **Contract:** `docs/api-contract.yaml` lists `/api/health` and `/api/auth/*`; they must keep working exactly as written (`scripts/check-contract.sh`).
- **No analytics.**

## Commands

| What | Command |
|---|---|
| Run everything | `docker compose up` (or `make run`) |
| Create the first administrator | `make seed` |
| Test (backend on PostgreSQL + frontend) | `scripts/test.sh` (or `make test`) |
| Lint | `scripts/lint.sh` |
| Format / check format | `scripts/format.sh` / `scripts/format.sh --check` |
| Build the frontend bundle | `npm --prefix frontend run build` (output `frontend/dist`) |
| Build the production image | `docker build -t starter .` |
| Apply migrations | `cd backend && uv run alembic upgrade head` |
| Backend only | `cd backend && uv run uvicorn app.main:app --reload --port 8080` |

Before you commit: `scripts/lint.sh && scripts/format.sh --check && scripts/test.sh` must pass.
