# Code Review Notes

## Purpose

This artifact captures feedback and observations from code review sessions. It
provides a record of reviewer comments, discussion points, and decisions for
traceability.

## Review Summary

An end-to-end quality review was performed across infrastructure, backend
(Django/DRF), and frontend (React), cross-checking the running code against
`api-contract.md` and the Cursor project rules. The codebase was found to be
clean and well-layered; the review surfaced one significant contract gap, several
correctness/perf bugs, and a set of documented, intentionally out-of-scope gaps.
All accepted findings were fixed with tests (see `review-fixes.md`).

## Pull Request Reference

- Branch: `master` (single-contributor; changes committed as
  `refactor: finalize application quality`, commit `df87236`).
- Scope: quality review + fixes only; no new product features.

## Reviewers

- AI reviewer: Cursor agent (defect-first, contract- and rules-based review).
- Human reviewer: project author (scope decisions, accept/reject, final sign-off).

## Feedback by Category

### Blocking / correctness

| # | Finding | Location |
|---|---------|----------|
| 1 | **Status transition endpoint unreachable.** Service, serializer, state machine, and tests exist and the update serializer tells clients to "use the transition endpoint," but no route exposed `POST /tickets/{id}/transition/` (documented in `api-contract.md` §10). | `apps/tickets/api/views/ticket.py`, `urls.py` |
| 2 | **Missing health endpoints.** Docker `HEALTHCHECK`/`healthcheck.sh` and docs reference `/api/v1/health/` + `/ready/`, but neither route existed → container would report `unhealthy`. | `config/urls.py`, `docker/backend/` |
| 3 | **Exception handler mislabeled errors.** DRF fallback stamped `code=VALIDATION_ERROR` on 405/406/415 while keeping the real status. | `apps/core/api/exception_handler.py` |
| 4 | **Non-atomic partial update.** `TicketUpdateSerializer.update` ran `assign_ticket` then `update_ticket` in separate transactions → possible half-applied update. | `apps/tickets/api/serializers/ticket.py` |

### Performance

| # | Finding | Location |
|---|---------|----------|
| 5 | **N+1 on comment serialization.** `ticket_id` used `source="ticket.id"`, loading the related ticket per comment. | `apps/comments/api/serializers/comment.py` |
| 6 | **Priority ordering was alphabetical**, not by severity, despite `TicketPriority.sort_order` existing. | `apps/tickets/api/filters.py` |

### Consistency / hygiene

| # | Finding | Location |
|---|---------|----------|
| 7 | **List calls triggered 301 redirects** — frontend sent `/tickets` and `/users` without trailing slashes. | `frontend/src/services/…` |
| 8 | **Misleading dead `search` param** on `userService` (backend `UserListView` ignores it). | `frontend/src/services/users/userService.ts` |
| 9 | **Undocumented prod env vars** (`SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS`). | `.env.example` |

## Discussion Notes

- **Fix vs. feature.** Findings 1 and 2 wire/existing-restore documented,
  infrastructure-referenced behavior using code that was already present and
  tested → treated as inconsistency fixes, not new features.
- **Out of scope (documented, not built):** no production compose/nginx/gunicorn;
  JWT auth endpoints from the contract not implemented (session auth used); no
  request throttling; no frontend status-change UI; coarse authorization; dead
  `UserCreate/UpdateSerializer` and empty `comments/urls.py` left in place. These
  are captured under **Known Limitations** in `README.md`.
- **Lint note:** `ruff` was never enforced and its isort ordering conflicts with
  the repo-wide import convention; new imports were kept consistent with existing
  code rather than making one file an outlier.

## Approval Status

**Approved.** All blocking and performance findings resolved; consistency items
addressed or explicitly documented. Backend 151 tests and frontend 56 tests pass
after fixes.

## Action Items

- [x] Fix all blocking, performance, and hygiene findings (see `review-fixes.md`).
- [x] Add regression tests for each behavior change.
- [x] Document intentionally-deferred items in `README.md` Known Limitations.
- [ ] (Future) Wire `ruff` and `pip-audit`/`npm audit` into CI.
- [ ] (Future) Add production serving path and status-change UI.
