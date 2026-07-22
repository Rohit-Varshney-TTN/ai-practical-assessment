# Test Results

## Purpose

This artifact records test execution outcomes, including pass/fail status,
coverage reports, and notable findings. It supports validation, review, and
audit activities.

## Test Run Summary

| Suite | Command | Tests | Result | Coverage |
|-------|---------|-------|--------|----------|
| Backend | `pytest --cov=apps --cov=config` | 151 | ✅ all passing | 86.82% total (gate: `fail_under=80`) |
| Frontend | `npm run test:coverage` | 56 (9 files) | ✅ all passing | 70.57% statements |

Run date: 2026-07-23.

## Environment

| Component | Value |
|-----------|-------|
| Backend | Python 3.14, Django 5.2, DRF 3.x, `pytest` + `pytest-django` + `pytest-cov` |
| Backend DB (tests) | In-memory SQLite (`config.settings.test`), fast password hasher, throttling disabled |
| Frontend | Node 22, Vitest 4, React Testing Library, MSW, jsdom |
| Isolation | Backend: per-test transaction rollback. Frontend: MSW handlers reset after each test; mocks cleared/restored |

## Results by Test Suite

### Backend (`backend/apps/**/tests/`)

| Layer | What is asserted | Status |
|-------|------------------|--------|
| Models | Constraints, `full_clean`, `__str__`, on-delete behavior | ✅ |
| Selectors | QuerySet results, ordering, search helpers | ✅ |
| Services | Business rules, assignment, workflow side effects, domain exceptions | ✅ |
| State machine | Allowed/blocked transitions, terminal states | ✅ |
| Serializers | Input validation, delegation to services | ✅ |
| API | HTTP status, error envelope, pagination, auth, search/filter, CSV export, transition, health | ✅ |

New tests added during the end-to-end review:
- `test_views.py` — status transition endpoint (success, invalid transition,
  terminal ticket, invalid status value, not found) and severity-based priority
  ordering; asserted `405` fallback now returns `code: "METHOD_NOT_ALLOWED"`.
- `test_health.py` — liveness and readiness respond `200` without auth.
- `test_exception_handler.py` — DRF fallback uses the exception's own code, not
  `VALIDATION_ERROR`.

### Frontend (`frontend/src/**/*.test.tsx`)

| Area | File | Status |
|------|------|--------|
| Shared UI | `components/ui/{FeedbackAlert,ConfirmDialog,EmptyState,RequestErrorAlert}.test.tsx` | ✅ |
| Ticket form | `components/tickets/TicketForm.test.tsx` | ✅ |
| Search & filters | `components/tickets/TicketFilters.test.tsx` | ✅ |
| Comments | `components/tickets/comments/CommentsSection.test.tsx` | ✅ |
| Ticket list page | `pages/TicketListPage.test.tsx` | ✅ |
| Ticket detail page | `pages/TicketDetailPage.test.tsx` | ✅ |

## Coverage Report

### Backend — 86.82% total (151 passed)

High-value layers are well covered; representative figures:

| Area | Coverage |
|------|----------|
| `services/workflow.py` (state machine) | 100% |
| `api/filtering.py`, `api/filters.py` | 100% / 97% |
| `api/serializers/ticket.py` | 99% |
| `api/views/ticket.py` | 91% |
| `services/ticket.py` | 87% |
| `seed/loader.py` | 82% |

Omitted by design: migrations, test modules, `manage.py`, and non-executed
settings/entrypoints (`asgi.py`, `wsgi.py`, `development.py`, `production.py`).

### Frontend — Vitest V8

| Metric | Coverage |
|--------|----------|
| Statements | 70.57% (379/537) |
| Branches | 59.01% (239/405) |
| Functions | 70.64% (142/201) |
| Lines | 70.47% (370/525) |

Coverage concentrates on the components and pages named in the brief
(`TicketForm` ~95%, `CommentForm` 100%, `RequestErrorAlert` 100%,
`TicketFilters` ~91%, `CommentsSection` ~97%, `TicketListPage` ~81%). Thin page
wrappers (`TicketCreatePage`, `TicketEditPage`), layouts, and context providers
are intentionally not covered.

## Failed Tests

None. All 151 backend and 56 frontend tests pass.

## Known Issues

- **CSV export in frontend tests:** the export uses an XHR `blob` response type
  that the MSW/jsdom bridge cannot serialize, so `exportTicketsCsv` is partially
  mocked in `TicketListPage.test.tsx` only. Every other network call runs through
  the real service + MSW stack. See `artifacts/debugging-notes.md`.
- **Frontend branch coverage (59%)** reflects untested wrappers/providers, not
  gaps in the tested feature components.

## Notes

- Backend coverage is gated in CI-style via `pyproject.toml` (`fail_under = 80`).
- Reproduce: see `backend/docs/TESTING.md` and `frontend/docs/TESTING.md`, or the
  **Running Tests** section of `README.md`.
