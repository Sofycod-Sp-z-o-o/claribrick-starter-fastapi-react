# Claribrick starter: FastAPI + React (Vite) + PostgreSQL

A starting point for a web product: a FastAPI backend with sign-in and roles, a React (Vite, TypeScript) frontend with a Material Design 3 theme, PostgreSQL,
tests, CI and a deploy to Google Cloud Run (staging). MIT license. This is a GitHub **template repository**: press **Use this template**, name your repository, clone it.

## From a fresh clone to a running app (under 10 minutes)

You need Docker (with Compose). Nothing else.

```bash
git clone <your repository> && cd <your repository>
docker compose up
```

Wait until the backend log says `started` (the first start builds the images and installs the frontend packages: a few minutes), then:

| What | Address |
|---|---|
| The frontend (hot reload) | http://localhost:5173 |
| The backend, serving the built bundle | http://localhost:8080 |
| Health | http://localhost:8080/api/health |
| Interactive API docs (not in production) | http://localhost:8080/api/docs |

Create the first administrator (the password is printed **once**; save it):

```bash
make seed        # docker compose exec backend python -m app.seed
```

Sign in at http://localhost:5173 with `admin@example.com` (change it with `SEED_ADMIN_EMAIL`) and the printed password.

## Commands

| What | Command |
|---|---|
| Run everything | `docker compose up` (or `make run`) |
| Test (backend on a real PostgreSQL, frontend) | `scripts/test.sh` (or `make test`) |
| Lint (ruff, mypy, eslint, tsc) | `scripts/lint.sh` (or `make lint`) |
| Format | `scripts/format.sh`; only check: `scripts/format.sh --check` (or `make format`) |
| Create the administrator | `make seed` |
| Apply the migrations | `make migrate`, or `cd backend && uv run alembic upgrade head` |

The scripts need [uv](https://docs.astral.sh/uv/) (Python 3.12) and Node 22 on your machine; `scripts/test.sh` starts PostgreSQL with Docker when it is not running.
The tests create their own throw-away database next to the development one and drop it afterwards.

## Database migrations

The first migration (`backend/alembic/versions/0001_users_and_sessions.py`) creates `users` and `sessions`. **It runs by itself**: the backend container applies
`alembic upgrade head` every time it starts, so an empty database needs no manual step. To run it yourself: `make migrate`. A new migration:

```bash
cd backend && uv run alembic revision --autogenerate -m "what changed"   # then read the file and commit it with the model
```

## What is inside

- `backend/` FastAPI (`app/api`, `core`, `db`, `models`, `services`), Alembic, tests. Settings come from environment variables (`.env.example` lists every one).
- `frontend/` React 18 + TypeScript + Vite: routing, API client, error boundary, app bar, navigation, empty state, sign-in and 404 pages, theme switch (light, dark, system).
- `styles/tokens.css` the Material Design 3 variables (`--md-sys-color-*`, `--md-sys-typescale-*`, `--md-sys-shape-*`) for the light and the dark theme. The interface uses
  only these variables; the Claribrick platform replaces the file with the tokens of your project.
- `docs/api-contract.yaml` the API (OpenAPI 3); `docs/prd.md` and `docs/infrastructure.md` are placeholders the platform fills; `CLAUDE.md` tells Claude Code how to work here.
- `.github/workflows/ci.yml` and `deploy-staging.yml`.

The API: `GET /api/health`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/session`. Passwords are hashed with Argon2id; sessions live in the
database; the cookie is HttpOnly, Secure, SameSite=Lax and a session ends after 8 hours of inactivity; repeated failed sign-ins from one address answer `429`.
Every error is `application/problem+json` `{type, title, status, code, detail}`. Roles: `admin` and `user`; protect an endpoint with `Depends(require_role("admin"))`.

> The cookie is `Secure`. Browsers accept it on `http://localhost`; for another plain-http host set `COOKIE_SECURE=false` (never in production).
> The sign-in limit counts in memory, per process; with several instances put a shared limit (for example at the load balancer) in front.

## Production build

`docker build -t starter .` builds ONE image: the frontend is compiled to a static bundle (`npm run build`, output `frontend/dist`) and copied into the Python image at
`/app/static`; the backend serves it (with the single-page-app fallback) next to `/api`. Set `APP_ENV=production` (it hides `/api/docs`) and provide `DATABASE_URL` from your secret store.

## CI

`.github/workflows/ci.yml` runs on every push and pull request: lint, test (PostgreSQL as a service), build, then `docker compose up` and the API contract over HTTP
(`scripts/check-contract.sh`: `GET /api/health` → 200 with `status`, `version`, `database`, `migration`; `POST /api/auth/login` with wrong data → 401 `invalid_credentials`;
`GET /api/auth/session` without a cookie → 401). Any failure turns the workflow red.

## Deploy to staging (Google Cloud Run)

`.github/workflows/deploy-staging.yml` publishes to Cloud Run when you start it: *Actions → Deploy to staging → Run workflow* (the inputs `project_id` and `region` are optional; the variables below are their defaults). There is no automatic deploy on push. The service, the migration job (`<service>-migrate`) and the image are named after the repository (`<repository name>-staging`, unless you set `CLOUD_RUN_SERVICE`), so every project created from this template gets its own service and none of them deploys into another's. It uses **Workload Identity
Federation**: GitHub proves who it is to Google, so no key is stored. The migrations run as a Cloud Run job **before** the new revision gets traffic; a failed migration stops the deploy.
The new revision is deployed without traffic, then gets it, and the health check must answer 200 — otherwise traffic goes back to the previous revision.

One-time setup in your Google Cloud project (a project, Cloud SQL for PostgreSQL, Artifact Registry, Secret Manager, a Workload Identity pool with a GitHub provider limited to your repository,
a service account with the roles *Cloud Run Admin*, *Artifact Registry Writer*, *Service Account User* and *Secret Manager Secret Accessor*), then set these **repository variables**
(Settings → Secrets and variables → Actions → Variables; none of them is a secret):

| Variable | Meaning |
|---|---|
| `GCP_PROJECT_ID` | the project id (parameter: no code change) |
| `GCP_REGION` | the region, default `europe-west1` |
| `GCP_WORKLOAD_IDENTITY_PROVIDER` | `projects/<number>/locations/global/workloadIdentityPools/<pool>/providers/<provider>` |
| `GCP_SERVICE_ACCOUNT` | the service account e-mail |
| `CLOUD_RUN_SECRETS` | Secret Manager references, e.g. `DATABASE_URL=starter-staging-database-url:latest` (the values stay in Secret Manager and are never printed) |
| `CLOUDSQL_INSTANCE` | `project:region:instance` (when the database is Cloud SQL) |
| `CLOUD_RUN_SERVICE`, `ARTIFACT_REGISTRY_REPOSITORY`, `CLOUD_RUN_PUBLIC` | optional: the service name, the registry repository (default `starter`), `false` to require Google sign-in |

Without a project (neither the input nor `GCP_PROJECT_ID`) the workflow stops at its first step with a message.

### Rollback

Send the traffic back to the previous revision (the workflow log prints its name as "Previous revision"; `gcloud run revisions list --service <service> --region <region>` lists all):

```bash
gcloud run services update-traffic <service> --region <region> --to-revisions <previous-revision>=100
```

A migration is not undone by this. Write migrations that the previous revision can still run against (add columns, do not drop them in the same release); to undo one use
`alembic downgrade -1` through a Cloud Run job with the previous image.

## License

MIT, Copyright (c) 2026 SOFYCOD Sp. z o.o. See `LICENSE`.
