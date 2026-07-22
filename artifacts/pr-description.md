# Pull Request Description

## Purpose

This artifact provides a template and record for pull request descriptions. It
ensures consistent communication of changes, motivation, and test plans for
reviewers.

## Title

feat: Support Ticket Management System (Django REST API + React SPA)

## Summary

- Full-stack support ticket system: layered Django/DRF API + React (Vite) SPA.
- Ticket CRUD, assignment, a strict status **workflow state machine**, comments,
  search/filter/sort, pagination, and per-user CSV export.
- Standardized error envelope (`code`/`message`/`details`/`request_id`) with a
  custom exception handler and request-ID middleware.
- Unauthenticated health probes; OpenAPI docs via `drf-spectacular`.
- Test suites: **151 backend** (`pytest`, ~87% coverage) and **56 frontend**
  (Vitest + RTL + MSW).
- Dockerized dev environment (PostgreSQL 17, Python 3.14 backend, Node 22
  frontend) with auto-migrations and healthchecks.

## Motivation

Provide an internal tool to create, assign, track, and discuss support tickets
through a controlled lifecycle, with a clean, testable, layered architecture that
keeps business logic out of views/serializers. See `requirements-analysis.md` and
`design-notes.md`.

## Changes

**Backend (`backend/`)**
- `apps/core`: UUID/timestamp base models, enums (`TicketStatus`,
  `TicketPriority`, `UserRole`), `ApplicationError` hierarchy + `ErrorCode`,
  standard responses/pagination, custom exception handler, request-ID
  middleware, and health endpoints.
- `apps/users`: custom user model, selectors, idempotent `seed_data` command,
  user-list API.
- `apps/tickets`: model, selectors, services (create/update/assign/transition),
  workflow state machine, serializers, filters (search/filter/severity ordering),
  ticket viewset (incl. `transition` action) and CSV export view.
- `apps/comments`: model, selector, service, nested comments API.
- `config`: split settings (base/dev/prod/test), env helpers, URLs.

**Frontend (`frontend/src/`)**
- Axios client (session cookies), typed services for tickets/comments/users.
- Hooks for data/loading/error; pages for list/detail/create/edit/home/404.
- Shared UI (tables, forms, comments, feedback/confirm dialogs, error/empty
  states); URL-driven search/filter/sort/pagination; CSV download.

**Infra & docs**
- Docker/Compose, entrypoint (wait-for-db + migrate), healthchecks.
- `.env.example`, README, TESTING docs, and process artifacts.

## Test Plan

- [x] `cd backend && pytest` → 151 passing, 86.82% coverage.
- [x] `cd frontend && npm test` → 56 passing; `npm run build` clean; `oxlint` clean.
- [x] `docker compose up --build` → services healthy; `seed_data` loads fixtures.
- [x] Manual API checks via Swagger UI (`/api/v1/docs/`): list/filter/sort/
      paginate, create/update, transition (allowed + rejected), comments, CSV
      export, health probes.
- [x] Error envelope verified for 400/401/404/405/422 responses.

## Screenshots or Recordings

Not included in this text artifact. Swagger UI at `/api/v1/docs/` and the SPA at
`http://localhost:5173` can be used for a live walkthrough. Frontend UX details
are documented in `frontend/docs/UI-IMPROVEMENTS.md`.

## Related Issues

Requirements and business rules are tracked by ID in `requirements-analysis.md` /
`acceptance-criteria.md` (e.g. `BR-09` export scope, `DD-06` terminal-state
locking, `FR-15–FR-19` transitions). End-to-end review findings and fixes:
`artifacts/code-review-notes.md`, `artifacts/review-fixes.md`.

## Checklist

- [x] One logical change per commit; Conventional Commits.
- [x] Business logic in services, not views/serializers.
- [x] Tests added/updated for behavior changes.
- [x] Lint/type checks pass on changed files.
- [x] No secrets or `.env` committed; `.env.example` documented.
- [x] Migrations included and run on startup.
- [x] API changes reflected in `api-contract.md` / OpenAPI.
- [x] Known limitations documented in `README.md`.
