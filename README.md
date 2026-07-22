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

## Technology Stack

### Backend

| Concern | Choice |
|---------|--------|
| Language | Python 3.14 |
| Framework | Django 5.2, Django REST Framework 3.x |
| Database | PostgreSQL 17 (`psycopg[binary]` 3.x) |
| Filtering | `django-filter` |
| API schema | `drf-spectacular` (OpenAPI 3) |
| CORS | `django-cors-headers` |
| Config | `python-dotenv` + typed env helpers (`config/env.py`) |
| Tests | `pytest`, `pytest-django`, `pytest-cov` |
| Lint/format | `ruff` (config in `pyproject.toml`) |

### Frontend

| Concern | Choice |
|---------|--------|
| Language | TypeScript |
| Framework | React 19 |
| Build tool | Vite |
| UI library | Material UI (MUI) v9 |
| Routing | React Router v7 |
| Forms | React Hook Form |
| HTTP | Axios (shared client, `withCredentials`) |
| Tests | Vitest, React Testing Library, MSW, jsdom |
| Lint | `oxlint` |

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
`users`, `tickets`, and `comments`.

## Setup Instructions

### Prerequisites

- **Docker** and **Docker Compose v2** (recommended path), _or_
- **Python 3.14+** and **Node.js 22+** with a local **PostgreSQL 17** for native
  development.

### Quick start (Docker)

```bash
# 1. Clone and enter the repo
cd ai-practical-assessment

# 2. Create your environment file
cp .env.example .env
#    (edit SECRET_KEY and POSTGRES_PASSWORD before any non-local use)

# 3. Build and start all services
docker compose up --build

# 4. Seed development data (in a second terminal)
docker compose exec backend python manage.py seed_data
```

Then open:

- Frontend: http://localhost:5173
- API root / Swagger UI: http://localhost:8000/api/v1/docs/
- Django admin: http://localhost:8000/admin/

> Migrations run automatically on backend startup (see
> [Running Migrations](#running-migrations)), so no manual `migrate` is required
> for the Docker path.

### Native setup (without Docker)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
export DJANGO_SETTINGS_MODULE=config.settings.development
python manage.py migrate
python manage.py seed_data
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

| Service | Image / build | Container port | Host port | Notes |
|---------|---------------|----------------|-----------|-------|
| `db` | `postgres:17-alpine` | 5432 | 5432 | Named volume `postgres_data`; `pg_isready` healthcheck |
| `backend` | `docker/backend/Dockerfile` (`python:3.14-slim`) | 8000 | `BACKEND_PORT` (8000) | Entrypoint waits for DB, runs migrations; healthcheck hits `/api/v1/health/` |
| `frontend` | `docker/frontend/Dockerfile` (`node:22-alpine`) | 5173 | `FRONTEND_PORT` (5173) | Vite dev server; healthcheck hits `/` |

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

| Variable | Used by | Default (dev) | Description |
|----------|---------|---------------|-------------|
| `SECRET_KEY` | backend | dev placeholder | Django signing key. **Replace in every non-local env.** |
| `DEBUG` | backend | `1` | Django debug mode (`0` in production). |
| `DJANGO_SETTINGS_MODULE` | backend | `config.settings.development` | Settings module: `development` / `production` / `test`. |
| `ALLOWED_HOSTS` | backend | `localhost,127.0.0.1,backend` | Comma-separated allowed hosts. |
| `LOG_LEVEL` | backend | `INFO` | Logging verbosity. |
| `CORS_ALLOWED_ORIGINS` | backend | Vite origins | Comma-separated allowed frontend origins. |
| `SECURE_SSL_REDIRECT` | backend (prod) | `1` | Force HTTPS redirect (production only). |
| `SECURE_HSTS_SECONDS` | backend (prod) | `31536000` | HSTS max-age (production only). |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | db, backend | see file | PostgreSQL credentials. |
| `POSTGRES_HOST` / `POSTGRES_PORT` | backend | `db` / `5432` | DB host/port (`localhost` for native). |
| `DATABASE_URL` | backend | constructed | Optional single connection string; overrides `POSTGRES_*`. |
| `DB_CONN_MAX_AGE` | backend | `60` | Persistent connection lifetime (seconds). |
| `SEED_USER_PASSWORD` | backend | `ChangeMe123!` | Default password for seeded users (dev only). |
| `VITE_API_URL` | frontend | `http://localhost:8000` | API base URL as seen by the browser (no trailing slash). |
| `VITE_APP_NAME` | frontend | `Support Tickets` | App title. |
| `VITE_API_TIMEOUT_MS` | frontend | `30000` | Axios timeout. |
| `BACKEND_PORT` / `FRONTEND_PORT` | compose | `8000` / `5173` | Host port mappings. |

## Running Migrations

The backend entrypoint (`docker/backend/entrypoint.sh`) runs
`python manage.py migrate --noinput` on every container start once `manage.py` is
present, so the Docker path needs no manual migration step.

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

| Email | Role | Password (dev) |
|-------|------|----------------|
| alice@company.com | User | `ChangeMe123!` |
| bob@company.com | Staff (admin access) | `ChangeMe123!` |
| carol@company.com | User | `ChangeMe123!` |
| dave@company.com | User | `ChangeMe123!` |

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
# via Docker:
docker compose exec backend pytest
```

Coverage is enforced at `fail_under = 80` (`pyproject.toml`). The suite uses an
in-memory SQLite database for speed and isolation. See `backend/docs/TESTING.md`.

Current status: **151 tests passing, ~87% total coverage.**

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

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health/` | Liveness probe (unauthenticated) |
| GET | `/health/ready/` | Readiness probe incl. DB check (unauthenticated) |
| GET | `/tickets/` | List tickets (search, filter, sort, paginate) |
| POST | `/tickets/` | Create a ticket |
| GET | `/tickets/{id}/` | Retrieve a ticket with comments |
| PATCH | `/tickets/{id}/` | Update ticket fields (not status) |
| POST | `/tickets/{id}/transition/` | Change ticket status via the workflow |
| GET | `/tickets/export/` | CSV export of the caller's tickets |
| GET | `/tickets/{id}/comments/` | List comments (chronological, paginated) |
| POST | `/tickets/{id}/comments/` | Add a comment |
| GET | `/users/` | List active users (for assignment) |

### Authentication

The API uses **DRF session authentication** with cookies. The frontend Axios
client sends `withCredentials: true`. The browsable-API login is available at
`/api-auth/login/`. (A token/JWT flow is described in `api-contract.md` but is
not implemented in this build — see [Known Limitations](#known-limitations).)

### Ticket list query parameters

`GET /api/v1/tickets/` — all filters combine with logical **AND**; results are
always paginated.

**Pagination**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | integer | `1` | Page number (≥ 1). Pages past the end return an empty `results` array. |
| `page_size` | integer | `25` | Results per page (1–100). |

**Search**

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `search` | string | Case-insensitive partial match on **title or description** | `?search=vpn` |
| `title` | string | Case-insensitive partial match on **title only** | `?title=vpn` |
| `description` | string | Case-insensitive partial match on **description only** | `?description=printer` |

Search uses SQL `ILIKE` semantics (special characters are treated literally).

**Filters**

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `status` | enum | `open`, `in_progress`, `resolved`, `closed`, `cancelled` | `?status=open` |
| `priority` | enum | `low`, `medium`, `high`, `critical` | `?priority=high` |
| `assigned_user` | UUID | Filter by assignee user ID | `?assigned_user={uuid}` |
| `created_by` | UUID | Filter by creator user ID | `?created_by={uuid}` |

Invalid enum values or unknown user IDs return `400 VALIDATION_ERROR`.

**Ordering**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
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

| Response header | Value |
|-----------------|-------|
| `Content-Type` | `text/csv` |
| `Content-Disposition` | `attachment; filename="my-tickets-YYYY-MM-DD.csv"` |

CSV columns: `id`, `title`, `description`, `priority`, `status`,
`assigned_user_email`, `created_by_email`, `created_at`, `updated_at`.

### Status transitions

`POST /api/v1/tickets/{id}/transition/` with body `{ "status": "in_progress" }`.
Allowed transitions:

| From | Allowed to |
|------|------------|
| `open` | `in_progress`, `cancelled` |
| `in_progress` | `resolved`, `cancelled` |
| `resolved` | `closed` |
| `closed` | (terminal) |
| `cancelled` | (terminal) |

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
│   │   └── comments/            # comment model, selectors, service, nested API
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
├── artifacts/                   # process artifacts (reviews, reflections, results)
├── ai-prompts/                  # AI prompt history by phase
└── *.md                         # requirements, design, api-contract, data-model, …
```

## Assumptions

- **Single-tenant / trusted internal users.** There is no organization or
  multi-tenancy scoping; any authenticated user can view and act on any ticket.
  Only CSV export is scoped to the caller's own tickets (BR-09).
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
- **Auth flow is session-only.** The JWT `login` / `token refresh` endpoints
  described in `api-contract.md` are not implemented; the app relies on DRF
  session auth and the browsable-API login.
- **No rate limiting.** The error envelope and handler support `429 RATE_LIMITED`
  and the frontend handles it for export, but no DRF throttle classes are
  configured.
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
