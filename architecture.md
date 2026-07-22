# Architecture

A concise architecture overview of the Support Ticket Management System. For
deeper rationale and decision records see `design-notes.md`; for the schema see
`data-model.md`; for the HTTP contract see `api-contract.md`.

## System Overview

Two deployable units talk over HTTP/JSON:

```
┌────────────────────┐        HTTPS / JSON (cookies)        ┌────────────────────┐
│  React SPA (Vite)  │  ───────────────────────────────▶   │  Django REST API   │
│  MUI + Axios       │  ◀───────────────────────────────   │  (DRF)             │
└────────────────────┘                                      └─────────┬──────────┘
                                                                       │ ORM
                                                                 ┌─────▼──────┐
                                                                 │ PostgreSQL │
                                                                 └────────────┘
```

- **Frontend:** React 19 + TypeScript SPA built with Vite, using Material UI and
  an Axios client configured with `withCredentials` for session cookies.
- **Backend:** Django 5 + Django REST Framework, layered, with PostgreSQL 17.
- **Auth:** DRF session authentication (cookie-based).

## Backend Layered Architecture

Business logic is kept out of views and serializers. Each request flows through
well-defined layers:

```
HTTP request
   │
   ▼
API layer            apps/<app>/api/            views, serializers, filters,
   │                                            pagination, permissions
   ▼
Services             apps/<app>/services/       writes, orchestration, workflow,
   │                                            transactions  (all mutations here)
   ▼
Selectors            apps/<app>/selectors/      reads/queries, no side effects
   │
   ▼
Models               apps/<app>/models/         schema, constraints, properties
   │
   ▼
PostgreSQL
```

Responsibilities:

- **API layer** — serialization, status codes, pagination, filtering, and auth.
  Serializers validate input and delegate to services; they contain no business
  rules.
- **Services** — the only place writes happen. Wrapped in `transaction.atomic`;
  enforce invariants and the status workflow; raise domain exceptions.
- **Selectors** — return QuerySets/domain objects with `select_related`/
  `prefetch_related` to avoid N+1; no mutations.
- **Models** — fields, constraints, indexes, and simple derived properties only.

### Bounded contexts (Django apps)

| App | Responsibility |
|-----|----------------|
| `core` | Shared infrastructure: base models (UUID + timestamps), enums, exception hierarchy + error codes, standard responses, pagination, request-ID middleware, health endpoints, custom exception handler |
| `users` | User model, selectors, idempotent seed command, user-list API |
| `tickets` | Ticket model, selectors, services, **status state machine**, serializers, filters, ticket viewset (+ transition action), CSV export |
| `comments` | Comment model, selector, service, nested comments API |

## Domain Model (summary)

- **User** — custom model, UUID PK, email as username, `is_staff` for admin.
- **Ticket** — UUID PK, `title`, `description`, `priority` (`low`/`medium`/
  `high`/`critical`), `status` (`open`/`in_progress`/`resolved`/`closed`/
  `cancelled`), `assigned_to` (nullable FK), `created_by` (protected FK),
  timestamps, and supporting indexes.
- **Comment** — UUID PK, FK to ticket (cascade), `message`, `created_by`
  (protected FK), `created_at`.

No soft-delete: tickets are retired via the `cancelled` status. See
`data-model.md`.

## Ticket Status State Machine

Transitions are enforced in the service layer (`apps/tickets/services/workflow.py`),
independent of HTTP concerns:

```
open ──▶ in_progress ──▶ resolved ──▶ closed
  │            │
  └──▶ cancelled ◀──┘
```

Terminal states (`closed`, `cancelled`) accept no further transitions and lock
ticket fields from edits (DD-06). Disallowed transitions raise
`InvalidStatusTransitionError` → `422 INVALID_STATUS_TRANSITION`.

## Cross-Cutting Concerns

- **Error handling** — a custom exception handler maps domain exceptions to a
  single error envelope `{ error: { code, message, details, request_id } }` with
  a stable `ErrorCode` set (`apps/core/api/exception_handler.py`).
- **Request correlation** — `RequestIdMiddleware` attaches an `X-Request-ID` to
  every response and threads it into error bodies and logs.
- **Configuration** — split settings (`base`/`development`/`production`/`test`)
  read via typed env helpers (`config/env.py`) backed by `python-dotenv`.
- **API documentation** — `drf-spectacular` generates the OpenAPI schema, Swagger
  UI, and ReDoc.
- **Pagination/filtering** — page-number pagination (`StandardPagination`) and
  `django-filter`-based filtering with a whitelisted, severity-aware ordering
  filter.

## Frontend Architecture

```
services/ (Axios API calls)
   │
   ▼
hooks/ (data + loading + error state)
   │
   ▼
pages/ + components/ (presentation)
```

- **services/** — one module per resource (tickets, comments, users) over a
  shared `httpClient` with a response interceptor that normalizes errors to a
  typed `ApiError`.
- **hooks/** — encapsulate fetch/loading/error/reload state.
- **URL as state** — the ticket list keeps search/filter/sort/pagination in the
  URL query string as the single source of truth.
- **Shared UI** — reusable feedback/confirm/empty/error components ensure
  consistent loading, empty, error, and success states (see
  `frontend/docs/UI-IMPROVEMENTS.md`).

## Runtime & Deployment

- **Local/dev:** Docker Compose runs PostgreSQL, the Django dev server, and the
  Vite dev server. The backend entrypoint waits for the database and runs
  migrations on startup; containers expose health probes at `/api/v1/health/`.
- **Production:** a dedicated production serving path (gunicorn, nginx static
  build, `docker-compose.prod.yml`) is not included in this build — see
  **Known Limitations** in `README.md`.

## Key Architectural Decisions

| Decision | Rationale |
|----------|-----------|
| Layered API → services → selectors → models | Keep business logic testable and out of the HTTP layer |
| UUID primary keys | Non-enumerable IDs, safe to expose in URLs |
| Status **state machine** in services | Enforce the workflow independently of transport |
| No soft-delete | Preserve history via `cancelled` status |
| Standard error envelope + request IDs | Consistent, debuggable client error handling |
| Session (cookie) auth | Simple, same-site SPA; JWT documented but not built |
