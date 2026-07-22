# Review Fixes

## Purpose

This artifact tracks changes made in response to code review feedback. It links
reviewer comments to specific fixes and verifies that all concerns have been
addressed.

## Review Reference

Source: `artifacts/code-review-notes.md` (end-to-end quality review).
Delivered in commit `df87236` (`refactor: finalize application quality`).
Constraint: fix inconsistencies and refactor duplication; **no new features**.

## Summary of Changes

Nine findings were addressed — four correctness/contract, two performance, three
consistency/hygiene — each with a regression test where behavior changed. No
business logic was altered except where the behavior itself was the bug.

## Fixes by Comment

| # | Finding | Fix | Files |
|---|---------|-----|-------|
| 1 | Transition endpoint unreachable | Added `@action(detail=True, methods=["post"], url_path="transition")` wiring the existing `TicketStatusTransitionSerializer` + `change_ticket_status` service; returns the updated ticket (contract §10). | `backend/apps/tickets/api/views/ticket.py` |
| 2 | Missing health endpoints | Added unauthenticated `LivenessView` + `ReadinessView` (DB check) and registered `/api/v1/health/` and `/api/v1/health/ready/`. | `backend/apps/core/api/health.py` (new), `backend/config/urls.py` |
| 3 | Error mislabeled as `VALIDATION_ERROR` | Fallback now derives the code from the exception's `default_code` (e.g. `METHOD_NOT_ALLOWED`). | `backend/apps/core/api/exception_handler.py` |
| 4 | Non-atomic partial update | Wrapped `assign_ticket` + `update_ticket` in a single `transaction.atomic()`. | `backend/apps/tickets/api/serializers/ticket.py` |
| 5 | N+1 on comments | `ticket_id` now reads the raw FK column (`serializers.UUIDField(read_only=True)`) instead of `source="ticket.id"`. | `backend/apps/comments/api/serializers/comment.py` |
| 6 | Alphabetical priority sort | `TicketOrderingFilter` annotates a severity rank so `ordering=priority` sorts `low → critical`. | `backend/apps/tickets/api/filters.py` |
| 7 | 301 redirects on list calls | Added trailing slashes to the tickets/users list GETs (and updated MSW handlers/tests). | `frontend/src/services/{tickets,users}/*`, `frontend/src/test/handlers.ts`, `pages/TicketListPage.test.tsx` |
| 8 | Misleading `search` param | Removed the unused `search` from `UserListParams`/`fetchUsers`. | `frontend/src/services/users/userService.ts` |
| 9 | Undocumented prod env vars | Documented `SECURE_SSL_REDIRECT` and `SECURE_HSTS_SECONDS` (production-only). | `.env.example` |

## Verification

- **Backend:** `pytest` → 151 passing, 86.82% coverage. New tests:
  `test_views.py` (transition ×5, severity ordering, `405` code),
  `test_health.py` (×2), `test_exception_handler.py` (fallback code).
- **Frontend:** `npm test` → 56 passing; `npm run build` clean; `oxlint` clean
  (only pre-existing fast-refresh warnings).
- **Lint:** IDE diagnostics clean on all edited files.

## Outstanding Items

Deferred by design (documented in `README.md` → Known Limitations), not
regressions:

- Production serving path (compose/nginx/gunicorn).
- JWT auth endpoints (session auth used instead).
- Request throttling (`429` path exists but no throttle classes).
- Frontend status-change UI (`StatusHistoryPlaceholder` stub).
- Wiring `ruff` into CI and reconciling its isort ordering repo-wide.

## Notes

Findings 1 and 2 restore documented, already-tested/infra-referenced behavior
using existing code, and were therefore treated as inconsistency fixes rather
than new features, consistent with the review constraint.
