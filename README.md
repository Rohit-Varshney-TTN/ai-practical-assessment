# Support Ticket Management System

An internal support ticket management system: a Django REST Framework API and a
React single-page application for creating, tracking, assigning, and commenting
on support tickets through a defined workflow.

---

## Project Overview

The system lets authenticated staff manage the full lifecycle of support
tickets. Users can create tickets, assign them to teammates, move them through a
strict status workflow (`open → in_progress → resolved → closed`, with
`cancelled` as an alternate terminal state), discuss them via comments, search
and filter the ticket list, and export their own tickets to CSV.

The backend is a layered DRF API (API → services → selectors → models) backed by
PostgreSQL. The frontend is a Vite/React SPA that consumes the API over an Axios
client with cookie-based session authentication.

Design and requirement documents live at the repository root and are the source
of truth for behavior:

- `requirements-analysis.md`, `acceptance-criteria.md` — what and why
- `design-notes.md`, `architecture.md`, `data-model.md` — how
- `api-contract.md` — the HTTP contract
- `ui-flow.md` — screen flows
- `implementation-plan.md`, `test-strategy.md` — delivery and testing approach

## Features

- **Ticket CRUD** — create, view, list, and edit tickets (delete is intentionally
  not supported; use the `cancelled` status instead).
- **Assignment** — assign/unassign tickets to active users.
- **Status workflow** — explicit state machine enforcing allowed transitions;
  terminal tickets (`closed`, `cancelled`) are locked from further edits.
- **Comments** — threaded, chronological comments per ticket (allowed even on
  terminal tickets).
- **Search & filtering** — search by title or description, filter by status,
  priority, assignee, or creator.
- **Sorting** — order by created/updated date, title, or priority (by severity,
  not alphabetically).
- **Pagination** — page-number pagination on all list endpoints.
- **CSV export** — export the current user's tickets honoring active filters.
- **Consistent error envelope** — every error returns a structured
  `{ error: { code, message, details, request_id } }` body.
- **Health probes** — unauthenticated liveness and readiness endpoints for
  orchestration.
- **OpenAPI docs** — auto-generated schema with Swagger UI and ReDoc.
- **AI Support Assistant (C2)** — optional embedded chat: **RAG** over a
  synthetic knowledge base, **MCP** tools for live tickets, **PostgreSQL**
  conversation memory, and an explicit agent workflow. See
  [docs/ai-assistant/README.md](docs/ai-assistant/README.md).

## Technology Stack

### Backend

| Concern     | Choice                                                    |
| ----------- | --------------------------------------------------------- |
| Language    | Python 3.14                                               |
| Framework   | Django 5.2, Django REST Framework 3.x                     |
| Database    | PostgreSQL 17 (`psycopg[binary]` 3.x)                   |
| Filtering   | `django-filter`                                         |
| API schema  | `drf-spectacular` (OpenAPI 3)                           |
| CORS        | `django-cors-headers`                                   |
| Config      | `python-dotenv` + typed env helpers (`config/env.py`) |
| Tests       | `pytest`, `pytest-django`, `pytest-cov`             |
| AI (optional) | `requirements-ai.txt`: `google-genai`, `chromadb`, `mcp`, Pydantic |
| Lint/format | `ruff` (config in `pyproject.toml`)                   |

### Frontend

| Concern    | Choice                                     |
| ---------- | ------------------------------------------ |
| Language   | TypeScript                                 |
| Framework  | React 19                                   |
| Build tool | Vite                                       |
| UI library | Material UI (MUI) v9                       |
| Routing    | React Router v7                            |
| Forms      | React Hook Form                            |
| HTTP       | Axios (shared client, `withCredentials`) |
| Tests      | Vitest, React Testing Library, MSW, jsdom  |
| Lint       | `oxlint`                                 |

### Infrastructure

Docker + Docker Compose (PostgreSQL 17, Python 3.14 backend, Node 22 frontend
dev server).

## Architecture Summary

Layered, framework-light architecture keeping business logic out of views and
serializers (see `architecture.md` / `design-notes.md`):

```
HTTP → API (views/serializers) → Services → Selectors → Models → PostgreSQL
```

- **Models** (`apps/*/models/`) — schema, constraints, and simple properties.
  All entities use UUID primary keys and `created_at`/`updated_at` timestamps
  via shared base models in `apps/core`.
- **Selectors** (`apps/*/selectors/`) — read/query logic returning QuerySets;
  no side effects. Use `select_related`/`prefetch_related` to avoid N+1.
- **Services** (`apps/*/services/`) — all writes, orchestration, and workflow
  enforcement, wrapped in transactions. The ticket status **state machine**
  lives in `apps/tickets/services/workflow.py`.
- **API layer** (`apps/*/api/`) — HTTP concerns only: serialization,
  status codes, pagination, filtering. A custom exception handler
  (`apps/core/api/exception_handler.py`) maps domain exceptions to the standard
  error envelope, and `RequestIdMiddleware` attaches an `X-Request-ID` to every
  response.

The frontend mirrors this separation: `services/` (API calls) → `hooks/`
(data/loading/error state) → `pages/` and `components/` (presentation). URL
query parameters are the single source of truth for list search/filter/sort/page
state.

Bounded contexts are split into Django apps: `core` (shared infrastructure),
`users`, `tickets`, `comments`, and **`ai_assistant`** (RAG, MCP, memory, agent).

## Setup guide (new clone)

This is the fastest way to run the ticket app **and** the AI support assistant on your machine.

### What you need

- [Docker](https://docs.docker.com/get-docker/) and **Docker Compose v2** (`docker compose version`)

No local Python or Node install is required for this path.

### Steps

```bash
# 1. Clone the repository and go into it
git clone <your-repo-url>
cd <repo-folder>

# 2. Create environment file (defaults are fine for local dev)
cp .env.example .env

# 3. Build and start database, API, and frontend (detached)
docker compose up --build -d

# 4. Wait until the backend is healthy (about 30–60 seconds on first build)
docker compose ps

# 5. Load sample users and tickets
docker compose exec backend python manage.py seed_data

# 6. Load the assistant knowledge base (RAG) — needed for policy/FAQ questions
docker compose exec backend python manage.py ingest_knowledge_base
```

**Open in the browser**

| What | URL |
| ---- | --- |
| Web app (login here) | http://localhost:5173 |
| API docs (Swagger) | http://localhost:8000/api/v1/docs/ |
| Django admin | http://localhost:8000/admin/ |

**Log in** with a seeded account (password `ChangeMe123!` unless you changed `SEED_USER_PASSWORD` in `.env`):

| Email | Role |
| ----- | ---- |
| `alice@company.com` | User |
| `bob@company.com` | Staff (admin) |

Use the **Support assistant** button in the app (bottom-right) to chat. In Docker dev, the assistant is already enabled with a **stub LLM** (no API key). Ticket tools use the same database as the rest of the app.

Migrations run automatically when the backend container starts (`docker-compose.override.yml`).

### Optional: use Google Gemini instead of stub

Edit `.env` (do not commit real keys):

```bash
ASSISTANT_LLM_PROVIDER=gemini
ASSISTANT_LLM_API_KEY=your-google-ai-studio-key
```

Restart the backend:

```bash
docker compose up -d backend
```

Docker Compose still sets `ASSISTANT_ENABLED=1` for local dev; Gemini settings come from `.env`.

### If something goes wrong

| Problem | What to do |
| ------- | ---------- |
| Backend keeps restarting | `docker compose logs backend --tail 80` — rebuild: `docker compose build backend && docker compose up -d backend` |
| `unapplied migration(s) ... ai_assistant` | `docker compose exec backend python manage.py migrate` |
| Assistant chat 503 / “disabled” | Ensure you use `docker compose` (not backend alone) so `docker-compose.override.yml` applies; or set `ASSISTANT_ENABLED=1` in `.env` and restart |
| `Unable to initialize vector store` | One-time fix: `docker compose exec -u root backend chown -R appuser:appgroup /var/assistant` then run `ingest_knowledge_base` again |
| Policy questions empty | Run step 6 (`ingest_knowledge_base`) |
| `ingest_knowledge_base` — `text-embedding-004` 404 | Use **`ASSISTANT_EMBEDDING_PROVIDER=deterministic`** for local ingest (set in `docker-compose.override.yml` by default), or set **`ASSISTANT_EMBEDDING_MODEL=gemini-embedding-001`** with a valid API key for Gemini embeddings. Run from repo root: `docker compose exec backend python manage.py ingest_knowledge_base` |
| Assistant chat — “degraded” / logs `gemini-2.x` **404 NOT_FOUND** | Google retired older Flash ids for new API keys. Set **`ASSISTANT_LLM_MODEL=gemini-3.5-flash-lite`** in `.env` (see `.env.example`), then `docker compose up -d backend`. For offline demo use **`ASSISTANT_LLM_PROVIDER=stub`**. |
| Port already in use | Change `BACKEND_PORT` / `FRONTEND_PORT` in `.env` |
| Frontend logs `vite: not found` | The `sts_frontend_node_modules` volume was empty (bind mount hides image deps). Restart: `docker compose up -d frontend` — dev override runs `npm ci` when `vite` is missing. Or once: `docker compose exec frontend npm ci`. |
| `compose up` — frontend name already in use | A **stopped** container still owns `support-ticket-system-frontend-1`. Remove it: `docker rm -f support-ticket-system-frontend-1`, then from **repo root** run `docker compose up -d` (not from `frontend/`). Or: `docker compose down --remove-orphans` then `up -d`. |
| `npm ci` EACCES on `frontend/node_modules` | A root-owned `node_modules` folder on the host blocks installs. Remove it and reinstall: `sudo rm -rf frontend/node_modules` then `cd frontend && npm ci` (or fix owner: `sudo chown -R $USER:$USER frontend/node_modules`). Prefer Docker dev: dependencies live in the `sts_frontend_node_modules` volume, not on the host. |

### More detail

- **AI assistant architecture & C2 demo scenarios:** [docs/ai-assistant/README.md](docs/ai-assistant/README.md)
- **All seed users and tickets:** [Seeding Data](#seeding-data) below
- **Run tests:** [Running Tests](#running-tests) below

### Native setup (without Docker)

Requires **Python 3.14+**, **Node.js 22+**, and **PostgreSQL 17**.

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
# Optional: AI assistant (RAG + MCP)
pip install -r requirements-ai.txt
export DJANGO_SETTINGS_MODULE=config.settings.development
# In .env: ASSISTANT_ENABLED=1, ASSISTANT_LLM_PROVIDER=stub, writable ASSISTANT_VECTOR_DB_PATH
python manage.py migrate
python manage.py seed_data
python manage.py ingest_knowledge_base
python manage.py runserver 0.0.0.0:8000

# Frontend (separate terminal)
cd frontend
npm ci
npm run dev
```

For native runs, point `POSTGRES_HOST=localhost` (or set `DATABASE_URL`) in
`.env` — see the commented block at the bottom of `.env.example`.

## Docker Usage

Two compose files are used:

- **`docker-compose.yml`** — base service definitions (db, backend, frontend).
- **`docker-compose.override.yml`** — auto-loaded for local development; adds
  host port mappings, source bind-mounts, and the dev `command`s (Django
  `runserver`, Vite dev server).

| Service      | Image / build                                        | Container port | Host port                | Notes                                                                          |
| ------------ | ---------------------------------------------------- | -------------- | ------------------------ | ------------------------------------------------------------------------------ |
| `db`       | `postgres:17-alpine`                               | 5432           | 5432                     | Named volume `postgres_data`; `pg_isready` healthcheck                     |
| `backend`  | `docker/backend/Dockerfile` (`python:3.14-slim`) | 8000           | `BACKEND_PORT` (8000)  | Entrypoint waits for DB, runs migrations; healthcheck hits `/api/v1/health/` |
| `frontend` | `docker/frontend/Dockerfile` (`node:22-alpine`)  | 5173           | `FRONTEND_PORT` (5173) | Vite dev server; healthcheck hits `/`                                        |

Common commands:

```bash
docker compose up --build            # build + start (foreground)
docker compose up -d                 # start detached
docker compose logs -f backend       # tail backend logs
docker compose exec backend bash     # shell into backend
docker compose exec backend python manage.py <command>
docker compose down                  # stop and remove containers
docker compose down -v               # ...and drop the database volume
```

> The base `docker-compose.yml` alone does not start the app servers (the base
> image `CMD` is a no-op); the dev servers come from
> `docker-compose.override.yml`, which Compose loads automatically. A dedicated
> production compose/serving path (gunicorn, nginx build) is **not** included —
> see [Known Limitations](#known-limitations).

## Environment Variables

All variables are documented with inline comments in **`.env.example`**. Copy it
to `.env` and adjust. Never commit `.env`.

| Variable                                                    | Used by        | Default (dev)                   | Description                                                   |
| ----------------------------------------------------------- | -------------- | ------------------------------- | ------------------------------------------------------------- |
| `SECRET_KEY`                                              | backend        | dev placeholder                 | Django signing key. **Replace in every non-local env.** |
| `DEBUG`                                                   | backend        | `1`                           | Django debug mode (`0` in production).                      |
| `DJANGO_SETTINGS_MODULE`                                  | backend        | `config.settings.development` | Settings module: `development` / `production` / `test`. |
| `ALLOWED_HOSTS`                                           | backend        | `localhost,127.0.0.1,backend` | Comma-separated allowed hosts.                                |
| `LOG_LEVEL`                                               | backend        | `INFO`                        | Logging verbosity.                                            |
| `CORS_ALLOWED_ORIGINS`                                    | backend        | Vite origins                    | Comma-separated allowed frontend origins.                     |
| `SECURE_SSL_REDIRECT`                                     | backend (prod) | `1`                           | Force HTTPS redirect (production only).                       |
| `SECURE_HSTS_SECONDS`                                     | backend (prod) | `31536000`                    | HSTS max-age (production only).                               |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | db, backend    | see file                        | PostgreSQL credentials.                                       |
| `POSTGRES_HOST` / `POSTGRES_PORT`                       | backend        | `db` / `5432`               | DB host/port (`localhost` for native).                      |
| `DATABASE_URL`                                            | backend        | constructed                     | Optional single connection string; overrides `POSTGRES_*`.  |
| `DB_CONN_MAX_AGE`                                         | backend        | `60`                          | Persistent connection lifetime (seconds).                     |
| `SEED_USER_PASSWORD`                                      | backend        | `ChangeMe123!`                | Default password for seeded users (dev only).                 |
| `VITE_API_URL`                                            | frontend       | `http://localhost:8000`       | API base URL as seen by the browser (no trailing slash).      |
| `VITE_APP_NAME`                                           | frontend       | `Support Tickets`             | App title.                                                    |
| `VITE_API_TIMEOUT_MS`                                     | frontend       | `30000`                       | Axios timeout.                                                |
| `BACKEND_PORT` / `FRONTEND_PORT`                        | compose        | `8000` / `5173`             | Host port mappings.                                           |

**AI assistant variables** (full list with comments in `.env.example`):
`ASSISTANT_ENABLED`, `ASSISTANT_LLM_*`, `ASSISTANT_EMBEDDING_*`,
`ASSISTANT_KNOWLEDGE_BASE_DIR`, `ASSISTANT_VECTOR_DB_*`, `ASSISTANT_RAG_*`,
`ASSISTANT_MCP_*`, `ASSISTANT_MEMORY_*`, `ASSISTANT_API_THROTTLE_RATE`,
`MCP_JWT_*` / `MCP_ACCESS_TOKEN` (stdio MCP). **Never commit API keys.**

## Running Migrations

The backend entrypoint (`docker/backend/entrypoint.sh`) runs
`python manage.py migrate --noinput` on every container **start**. Local dev also
runs migrate before `runserver` via `docker-compose.override.yml`. After pulling
new migration files while containers are already running, run migrate manually
(see [AI troubleshooting](#assistant-troubleshooting)).

Run manually when needed:

```bash
# Docker
docker compose exec backend python manage.py migrate

# Native
cd backend && python manage.py migrate

# Create new migrations after model changes
python manage.py makemigrations
```

Migrations live under `backend/apps/<app>/migrations/`.

## Seeding Data

The idempotent `seed_data` management command loads development fixtures for
users, tickets, and comments (see `data-model.md`). It is safe to run repeatedly
— it uses `get_or_create` on natural keys (user email, ticket title, comment
ticket+author+message).

```bash
# Docker
docker compose exec backend python manage.py seed_data

# Native
cd backend && python manage.py seed_data

# Override the created users' password
python manage.py seed_data --password 'MyDevPassword123!'
```

Password precedence: `--password` → `SEED_USER_PASSWORD` env → `ChangeMe123!`.

**Seed users** (log in with any seeded email):

| Email             | Role                 | Password (dev)   |
| ----------------- | -------------------- | ---------------- |
| alice@company.com | User                 | `ChangeMe123!` |
| bob@company.com   | Staff (admin access) | `ChangeMe123!` |
| carol@company.com | User                 | `ChangeMe123!` |
| dave@company.com  | User                 | `ChangeMe123!` |

The seed also creates one ticket per workflow status plus a critical open
ticket, and a few sample comments.

**Reset seed data:** drop and recreate the database (`docker compose down -v`),
then start again and re-run `seed_data`.

## Running Tests

### Backend (pytest)

```bash
cd backend
pip install -r requirements-dev.txt        # pytest, pytest-django, pytest-cov
pytest                                      # run the suite
pytest --cov=apps --cov=config --cov-report=term-missing --cov-report=html
# via Docker (install dev deps once for assistant suite):
docker compose exec backend pip install -q -r requirements-dev.txt
docker compose exec backend python -m pytest
docker compose exec backend python -m pytest tests/ai_assistant -v   # C2 assistant (129 tests)
```

Coverage is enforced at `fail_under = 80` (`pyproject.toml`). The suite uses an
in-memory SQLite database for speed and isolation. See `backend/docs/TESTING.md`.

**AI assistant:** 129 pytest cases under `tests/ai_assistant/` (unit, integration,
security, 12 evaluation scenarios). See [final report](docs/ai-assistant/final-report.md).

### Frontend (Vitest)

```bash
cd frontend
npm ci
npm test                 # run once
npm run test:watch       # watch mode
npm run test:coverage    # V8 coverage report (text + html + lcov)
```

Tests mock HTTP at the network boundary with MSW so the real hooks/services/axios
stack executes. See `frontend/docs/TESTING.md`.

Current status: **56 tests passing across 9 files.**

## API Documentation

Interactive and machine-readable docs are generated by `drf-spectacular`:

- **OpenAPI schema:** `GET /api/v1/schema/`
- **Swagger UI:** `GET /api/v1/docs/`
- **ReDoc:** `GET /api/v1/redoc/`

The authoritative contract is `api-contract.md`. Summary of endpoints (all under
`/api/v1/`, trailing slashes required; all business endpoints require
authentication):

| Method | Path                          | Description                                      |
| ------ | ----------------------------- | ------------------------------------------------ |
| GET    | `/health/`                  | Liveness probe (unauthenticated)                 |
| GET    | `/health/ready/`            | Readiness probe incl. DB check (unauthenticated) |
| GET    | `/tickets/`                 | List tickets (search, filter, sort, paginate)    |
| POST   | `/tickets/`                 | Create a ticket                                  |
| GET    | `/tickets/{id}/`            | Retrieve a ticket with comments                  |
| PATCH  | `/tickets/{id}/`            | Update ticket fields (not status)                |
| POST   | `/tickets/{id}/transition/` | Change ticket status via the workflow            |
| GET    | `/tickets/export/`          | CSV export of the caller's tickets               |
| GET    | `/tickets/{id}/comments/`   | List comments (chronological, paginated)         |
| POST   | `/tickets/{id}/comments/`   | Add a comment                                    |
| GET    | `/users/`                   | List active users (for assignment)               |
| POST   | `/assistant/chat/`          | AI assistant message (requires `ASSISTANT_ENABLED`) |
| GET    | `/assistant/conversations/` | List caller's assistant conversations            |
| POST   | `/assistant/conversations/{id}/confirmation/` | Approve/reject pending ticket op |
| GET    | `/assistant/health/`        | Assistant readiness (auth required)              |

### Authentication

The API uses **JWT Bearer authentication** (`djangorestframework-simplejwt`).
Login: `POST /api/v1/auth/login/` with `{ "email", "password" }` returns
`access` / `refresh`. The frontend stores the access token and sends
`Authorization: Bearer <access>`. Session login remains available for the
browsable API at `/api-auth/login/`.

### Ticket list query parameters

`GET /api/v1/tickets/` — all filters combine with logical **AND**; results are
always paginated.

**Pagination**

| Parameter     | Type    | Default | Description                                                               |
| ------------- | ------- | ------- | ------------------------------------------------------------------------- |
| `page`      | integer | `1`   | Page number (≥ 1). Pages past the end return an empty `results` array. |
| `page_size` | integer | `25`  | Results per page (1–100).                                                |

**Search**

| Parameter       | Type   | Description                                                      | Example                  |
| --------------- | ------ | ---------------------------------------------------------------- | ------------------------ |
| `search`      | string | Case-insensitive partial match on **title or description** | `?search=vpn`          |
| `title`       | string | Case-insensitive partial match on **title only**           | `?title=vpn`           |
| `description` | string | Case-insensitive partial match on **description only**     | `?description=printer` |

Search uses SQL `ILIKE` semantics (special characters are treated literally).

**Filters**

| Parameter         | Type | Description                                                        | Example                   |
| ----------------- | ---- | ------------------------------------------------------------------ | ------------------------- |
| `status`        | enum | `open`, `in_progress`, `resolved`, `closed`, `cancelled` | `?status=open`          |
| `priority`      | enum | `low`, `medium`, `high`, `critical`                        | `?priority=high`        |
| `assigned_user` | UUID | Filter by assignee user ID                                         | `?assigned_user={uuid}` |
| `scope`         | enum | `all` (default) or `mine` — `mine` limits to tickets **created by** the caller | `?scope=mine`           |
| `created_by`    | UUID | Filter by creator user ID (independent of `scope`)                 | `?created_by={uuid}`    |

Invalid enum values or unknown user IDs return `400 VALIDATION_ERROR`.

**Ordering**

| Parameter    | Type   | Default         | Description                             |
| ------------ | ------ | --------------- | --------------------------------------- |
| `ordering` | string | `-created_at` | Sort field; prefix `-` for descending |

Allowed values: `created_at`, `updated_at`, `priority`, `title` (each with a `-`
descending variant). `priority` sorts by **severity** (`low → critical`), not
alphabetically. Invalid `ordering` values return `400 VALIDATION_ERROR`.

Example:

```http
GET /api/v1/tickets/?search=vpn&status=open&priority=high&ordering=-updated_at&page=1&page_size=25
```

### Ticket CSV export

`GET /api/v1/tickets/export/` downloads a CSV. It accepts the same **search**,
**filter**, and **ordering** parameters as the list endpoint, but scope is always
limited to tickets **created by the authenticated user** (BR-09); filters cannot
expand beyond that scope.

| Response header         | Value                                                |
| ----------------------- | ---------------------------------------------------- |
| `Content-Type`        | `text/csv`                                         |
| `Content-Disposition` | `attachment; filename="my-tickets-YYYY-MM-DD.csv"` |

CSV columns: `id`, `title`, `description`, `priority`, `status`,
`assigned_user_email`, `created_by_email`, `created_at`, `updated_at`.

### Status transitions

`POST /api/v1/tickets/{id}/transition/` with body `{ "status": "in_progress" }`.
Allowed transitions:

| From            | Allowed to                     |
| --------------- | ------------------------------ |
| `open`        | `in_progress`, `cancelled` |
| `in_progress` | `resolved`, `cancelled`    |
| `resolved`    | `closed`                     |
| `closed`      | (terminal)                     |
| `cancelled`   | (terminal)                     |

Disallowed transitions return `422 INVALID_STATUS_TRANSITION`.

### Error envelope

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": [{ "field": "title", "message": "This field may not be blank." }],
    "request_id": "…"
  }
}
```

## Project Structure

```
.
├── backend/
│   ├── apps/
│   │   ├── core/                # shared: base models, enums, exceptions,
│   │   │   ├── api/             #   error handler, responses, pagination, health
│   │   │   ├── enums/           #   TicketStatus, TicketPriority, UserRole
│   │   │   ├── exceptions/      #   ApplicationError hierarchy, ErrorCode
│   │   │   └── models/          #   UUID + timestamp base models
│   │   ├── users/               # user model, selectors, seed, user list API
│   │   │   ├── management/      #   seed_data command
│   │   │   └── seed/            #   fixtures + idempotent loader
│   │   ├── tickets/             # ticket model, selectors, services, workflow,
│   │   │   ├── api/             #   viewset, serializers, filters, export
│   │   │   └── services/        #   create/update/assign/transition + state machine
│   │   ├── comments/            # comment model, selectors, service, nested API
│   │   └── ai_assistant/        # RAG, MCP, memory, agent, assistant API
│   ├── tests/ai_assistant/      # assistant unit/integration/security/evaluation
│   ├── config/                  # settings (base/dev/prod/test), urls, env, middleware
│   ├── requirements.txt         # runtime deps
│   ├── requirements-dev.txt     # test/dev deps
│   ├── pyproject.toml           # pytest, coverage, ruff, mypy config
│   └── manage.py
├── frontend/
│   └── src/
│       ├── services/            # httpClient + tickets/comments/users APIs
│       ├── hooks/               # useTickets, useTicket, useComments, useUsers, …
│       ├── pages/               # list, detail, create, edit, home, 404
│       ├── components/          # tables, tickets, comments, ui, common, navigation
│       ├── constants/, types/, utils/, theme/, context/, layouts/, routes/
│       └── test/                # Vitest setup, MSW handlers, factories, render
├── docker/                      # backend & frontend Dockerfiles, entrypoint, healthchecks
├── docker-compose.yml           # base services
├── docker-compose.override.yml  # dev overrides (ports, mounts, commands)
├── .env.example                 # documented environment template
├── docs/ai-assistant/           # C2 architecture, flows, demo guide, final report
├── data/support_assistant_rag_knowledge_base/  # synthetic RAG Markdown (KB only)
├── artifacts/                   # process artifacts (reviews, reflections, results)
├── ai-prompts/                  # AI prompt history by phase
└── *.md                         # requirements, design, api-contract, data-model, …
```

## Assumptions

- **Single-tenant / trusted internal users.** There is no organization or
  multi-tenancy layer; by default any authenticated user can list and work on
  **all** tickets in the workspace (`scope=all`). Use `scope=mine` on the list API
  (or **My tickets** in the UI) to see only tickets you created. CSV export is
  always limited to your own tickets regardless of the list view (BR-09).
- **Session/cookie auth is sufficient** for this build; the frontend and backend
  are deployed same-site so cookies work without a token flow.
- **Users are pre-provisioned** (via seed data or admin); there is no
  self-registration or password-reset flow.
- **Ticket titles are effectively unique** for seeding purposes (the seed loader
  keys on title); the database itself does not enforce title uniqueness.
- **No hard deletes.** Tickets are retired via the `cancelled` status rather than
  deletion, so history is preserved.
- **Comments remain open on terminal tickets** (DD-07) even though ticket fields
  are locked.
- **Latest stable dependency versions** are used within the pinned ranges in
  `requirements.txt` / `package.json`.

## Known Limitations

- **No production serving path.** There is no `docker-compose.prod.yml`, no nginx
  static build, and no gunicorn; the frontend is served via the Vite dev server
  and the backend via `runserver`. Production deployment is out of scope for this
  build.
- **Assistant rate limit only.** General ticket APIs are not throttled; assistant
  chat uses `ASSISTANT_API_THROTTLE_RATE`.
- **AI assistant off by default.** Enable with `ASSISTANT_ENABLED=1`; Gemini key
  required for non-stub LLM/embeddings in production-like mode.
- **No status-change UI.** The backend `transition` endpoint is fully
  implemented and tested, but the frontend does not yet expose a control to
  change status (`StatusHistoryPlaceholder` is a stub for a future milestone).
- **Authorization is coarse.** Permissions are "authenticated users only"; there
  is no object-level/role-based authorization beyond Django `is_staff` for admin.
- **Coverage is uneven on the frontend.** Tested components/pages are well
  covered, but thin page wrappers, layouts, and providers are not (see
  [Running Tests](#running-tests) and `frontend/docs/TESTING.md`).
- **`ruff` is not wired into CI** and the existing codebase predates it, so its
  isort ordering differs from the committed style in some files.
