# Test Strategy

## Purpose

This document defines the complete testing approach for the internal **Support Ticket Management System**. It establishes testing objectives, levels, tools, environments, coverage goals, and quality gates required before the application is considered production-ready.

**Audience:** Developers, QA engineers, reviewers, and technical leads.

**Scope:** Testing strategy and scenarios only — no test code.

**Reference documents:**

| Document | Role in Testing |
|----------|-----------------|
| `requirements-analysis.md` | Source requirements (FR, NFR, BR, EC) |
| `acceptance-criteria.md` | Testable acceptance criteria and QA-01–QA-22 scenarios |
| `design-notes.md` | Architecture, design decisions, error/logging standards |
| `api-contract.md` | API behaviour contract |
| `data-model.md` | Entity constraints and seed data |
| `ui-flow.md` | UI behaviour and user journeys |
| `implementation-plan.md` | Milestone M-17 testing completion gate |

---

## Testing Objectives

| # | Objective |
|---|-----------|
| TO-01 | Verify all functional requirements FR-01 through FR-30 are correctly implemented |
| TO-02 | Verify all business rules BR-01 through BR-11 are enforced |
| TO-03 | Confirm workflow state machine rejects all invalid transitions (FR-15–FR-19) |
| TO-04 | Confirm CSV export is strictly limited to tickets created by the authenticated user (BR-09) |
| TO-05 | Confirm server-side validation on all user inputs (NFR-17) |
| TO-06 | Confirm consistent API error responses and centralized exception handling (NFR-18, NFR-19) |
| TO-07 | Confirm structured, meaningful logging without sensitive data leakage (NFR-20, NFR-21) |
| TO-08 | Confirm UI behaviour matches `ui-flow.md` for all primary user journeys |
| TO-09 | Prevent regressions through automated tests integrated into CI |
| TO-10 | Provide confidence for production readiness via defined quality gates |

### Quality Principles

1. **Test behaviour, not implementation** — Assert outcomes visible to users and API consumers.
2. **Test at the right layer** — Unit tests for business logic; integration tests for API and database; UI tests for user interactions.
3. **Fail fast** — Run fast unit tests on every commit; full suite in CI.
4. **Deterministic tests** — No order dependence, no real network, controlled time where needed.
5. **Every bug fix includes a regression test** — Named `test_regression_<ticket>_<description>`.
6. **Backend is authoritative** — Workflow, validation, and export scope must pass without relying on frontend-only enforcement.

---

## Testing Pyramid

```mermaid
graph TB
    subgraph pyramid["Testing Pyramid"]
        E2E["Manual / Exploratory\n(smallest volume)"]
        INT["Integration & API Tests\n(medium volume)"]
        UNIT["Unit Tests\n(largest volume)"]
    end

    UNIT --> INT
    INT --> E2E
```

| Layer | Scope | Tools | Run Frequency |
|-------|-------|-------|---------------|
| **Unit** | Services, selectors, serializers, models, utilities, hooks | pytest, Vitest | Every commit (CI) |
| **Integration** | API + database, auth, migrations | pytest + PostgreSQL, DRF APIClient | Every commit (CI) |
| **Frontend** | Components, hooks, user interactions | Vitest, React Testing Library, MSW | Every commit (CI) |
| **End-to-end / Manual** | Full user journeys in browser | Manual checklist, Docker Compose stack | Pre-release, milestone gates |
| **Non-functional** | Logging, persistence, Docker health | Manual + automated smoke | Pre-release |

### Distribution Target

| Layer | Approximate Share of Tests |
|-------|---------------------------|
| Unit (backend services, selectors) | 40% |
| API integration | 30% |
| Frontend (component + hook) | 20% |
| Manual / exploratory | 10% (scenario-based, not automated count) |

---

## Unit Testing Strategy

### Backend Unit Tests

| Target | Location | Focus |
|--------|----------|-------|
| **Services** | `apps/tickets/tests/test_services.py` | Business logic, workflow, export scope |
| **Workflow** | `apps/tickets/tests/test_workflow.py` | State machine — all allowed and denied transitions |
| **Selectors** | `apps/tickets/tests/test_selectors.py` | Query correctness, filter logic, `assertNumQueries` |
| **Models** | `apps/tickets/tests/test_models.py` | Defaults, constraints, enum choices |
| **Serializers** | `apps/tickets/tests/test_serializers.py` | Field validation; no business logic leakage |
| **Exceptions** | `apps/tickets/tests/test_exceptions.py` | Domain exception mapping preparation |
| **Auth** | `apps/users/tests/` | Login success/failure, inactive user |

### Unit Test Rules

- Mock external boundaries only (email, clock) — not the unit under test.
- Use `factory_boy` factories in `tests/factories.py` for test data.
- Services tested without HTTP layer — call service functions directly.
- Selectors tested against real test database (pytest-django) with rolled-back transactions.
- Parametrize workflow tests: every cell in the transition matrix.

### Frontend Unit Tests

| Target | Location | Focus |
|--------|----------|-------|
| **Utilities** | `src/utils/**/*.test.ts` | Pure functions, error normalization |
| **Hooks** | `src/features/**/hooks/*.test.ts` | Auth state, ticket fetching, filter state |
| **Schemas** | `src/features/**/schemas/*.test.ts` | Zod validation rules |

### Naming Convention

```text
test_<unit>_<scenario>_<expected_outcome>
```

Examples:
- `test_transition_ticket_open_to_resolved_raises_error`
- `test_export_csv_excludes_tickets_not_created_by_user`

---

## Integration Testing Strategy

### Scope

Integration tests verify that layers work together correctly: API → Service → Selector → Model → PostgreSQL.

| Area | What's Integrated |
|------|-------------------|
| Ticket CRUD | API + services + database |
| Comments | Nested API + FK integrity |
| Authentication | JWT + protected endpoints |
| Pagination | API + selector + count queries |
| Migrations | `migrate` on clean test database |
| Seed command | `seed_data` management command |

### Database

- Use PostgreSQL in CI (not SQLite) to match production behaviour.
- Each test runs in a transaction rolled back after completion (`pytest.mark.django_db`).
- Never use production database for tests.

### Key Integration Scenarios

| ID | Scenario |
|----|----------|
| INT-01 | Create ticket persists all fields with correct defaults (`open`, `medium`) |
| INT-02 | Update ticket refreshes `updated_at` |
| INT-03 | Comment creation fails for non-existent ticket |
| INT-04 | Ticket list returns paginated results with correct count |
| INT-05 | Login returns valid JWT; protected endpoint accepts token |
| INT-06 | Data persists after simulated container restart (QA-19) |

---

## API Testing Strategy

### Approach

API tests use DRF `APIClient` or `pytest` fixtures (`auth_client`, `api_client`) to exercise endpoints per `api-contract.md`.

| Endpoint Group | Test Focus |
|----------------|------------|
| `POST /api/v1/auth/login/` | Success, invalid credentials, inactive user, rate limit |
| `POST /api/v1/auth/token/refresh/` | Valid refresh, expired refresh |
| `GET /api/v1/users/` | Auth required, pagination, active users only |
| `GET /api/v1/tickets/` | Pagination, filters, search, ordering, auth |
| `POST /api/v1/tickets/` | Create with/without assignee, validation failures |
| `GET /api/v1/tickets/{id}/` | Detail with comments, 404 |
| `PATCH /api/v1/tickets/{id}/` | Field updates, terminal state rejection, status rejected |
| `POST /api/v1/tickets/{id}/transition/` | All workflow paths |
| `GET /api/v1/tickets/export/` | Creator scope, CSV format, empty export |
| `GET/POST /api/v1/tickets/{id}/comments/` | CRUD, validation |
| `GET /api/v1/health/` | Liveness |
| `GET /api/v1/health/ready/` | DB connectivity |

### API Assertion Standards

| Assertion | Required |
|-----------|----------|
| HTTP status code | Always |
| Response body shape | Always |
| Error envelope structure (`error.code`, `error.message`, `error.request_id`) | On error responses |
| Pagination fields (`count`, `next`, `previous`, `results`) | On list endpoints |
| Auth header rejection | 401 without token |
| No stack traces in response body | Production settings |

### API Test Fixtures

| Fixture | Description |
|---------|-------------|
| `api_client` | Unauthenticated client |
| `auth_client` | Client with valid JWT for alice |
| `bob_client` | Client with valid JWT for bob |
| `ticket_factory` | Creates tickets in various states |
| `comment_factory` | Creates comments on tickets |

---

## Frontend Testing Strategy

### Stack

| Tool | Purpose |
|------|---------|
| **Vitest** | Test runner |
| **React Testing Library** | Component and interaction tests |
| **MSW (Mock Service Worker)** | API mocking |
| **@testing-library/user-event** | Realistic user interactions |

### What to Test

| Type | Examples |
|------|----------|
| **Component render** | Ticket list renders rows; badges show correct labels |
| **Form validation** | Create ticket rejects empty title before API call |
| **User interaction** | Login flow, create ticket, add comment |
| **Error display** | Invalid transition shows API error message |
| **Loading states** | Submit button disabled while loading |
| **Empty states** | No results message when filter matches nothing |
| **Auth guard** | Unauthenticated user redirected to login |

### What Not to Test

- Third-party library internals (React Router, TanStack Query implementation).
- Pixel-perfect visual design (use manual review).
- API business logic (covered by backend tests).

### MSW Handler Strategy

- Default handlers return seed-like data for happy paths.
- Per-test handler overrides for error scenarios (422, 401, 500).
- Handlers mirror `api-contract.md` response shapes.

### Render Helpers

```text
renderWithProviders(ui, { authUser: alice })
```

Provides AuthProvider, QueryClientProvider, and Router context.

---

## State Machine Testing

The ticket workflow is the highest-risk business logic. It requires exhaustive testing at the **service layer** and confirmation at the **API layer**.

### Transition Matrix (Must Be Fully Covered)

| From \ To | `in_progress` | `resolved` | `closed` | `cancelled` |
|-----------|---------------|------------|----------|-------------|
| `open` | ✅ Allow | ❌ Deny | ❌ Deny | ✅ Allow |
| `in_progress` | ❌ Deny | ✅ Allow | ❌ Deny | ✅ Allow |
| `resolved` | ❌ Deny | ❌ Deny | ✅ Allow | ❌ Deny |
| `closed` | ❌ Deny | ❌ Deny | ❌ Deny | ❌ Deny |
| `cancelled` | ❌ Deny | ❌ Deny | ❌ Deny | ❌ Deny |

### State Machine Test Levels

| Level | Test Type | Coverage |
|-------|-----------|----------|
| Service | Parametrized unit tests | Every ✅ and ❌ cell |
| API | Integration tests | Representative allowed + all denied categories |
| Frontend | Component test | Only valid buttons rendered per state |
| Manual | QA-04–QA-07 | Full happy path and invalid attempts in UI |

### State Machine Scenarios

| ID | Scenario | Expected |
|----|----------|----------|
| SM-01 | `open` → `in_progress` | Success; status updated |
| SM-02 | `in_progress` → `resolved` | Success |
| SM-03 | `resolved` → `closed` | Success |
| SM-04 | `open` → `cancelled` | Success |
| SM-05 | `in_progress` → `cancelled` | Success |
| SM-06 | `open` → `resolved` | 422 `INVALID_STATUS_TRANSITION` |
| SM-07 | `open` → `closed` | 422 |
| SM-08 | `resolved` → `open` | 422 |
| SM-09 | `in_progress` → `open` | 422 |
| SM-10 | `closed` → any | 422 `TICKET_NOT_EDITABLE` |
| SM-11 | `cancelled` → any | 422 `TICKET_NOT_EDITABLE` |
| SM-12 | Rejected transition leaves status unchanged | DB state verified |
| SM-13 | API direct call bypassing UI still enforces rules | QA-18 |

---

## Validation Testing

### Server-Side Validation (Mandatory)

All validation must be proven at the API layer regardless of frontend behaviour.

| Field / Action | Test Cases |
|----------------|------------|
| Title | Missing, empty, whitespace-only, > 200 chars |
| Description | Missing, empty, > 5000 chars |
| Priority | Invalid enum value |
| Assigned user | Non-existent UUID, inactive user |
| Status transition | Invalid target status, missing status field |
| Comment message | Empty, whitespace-only, > 2000 chars |
| Comment ticket | Non-existent ticket ID |
| Pagination | `page_size` > 100, `page` = 0, invalid ordering |
| Filters | Invalid status, invalid priority, invalid user UUID |
| PATCH with `status` field | Rejected on update endpoint (use transition endpoint) |

### Client-Side Validation

| Area | Test Approach |
|------|---------------|
| Form fields | Component tests with RTL + user-event |
| Character counters | Display correct remaining chars |
| Submit disabled | Button disabled when form invalid |

### Validation Error Response

| Assertion | Detail |
|-----------|--------|
| Status code | 400 for field validation |
| Error code | `VALIDATION_ERROR` |
| Details array | Contains `field` and `message` per invalid field |
| No partial save | Invalid create/update does not persist data |

---

## Error Handling Testing

| ID | Scenario | Expected HTTP | Expected `error.code` |
|----|----------|---------------|----------------------|
| EH-01 | No auth token on protected endpoint | 401 | `AUTHENTICATION_REQUIRED` |
| EH-02 | Expired access token | 401 | `AUTHENTICATION_REQUIRED` |
| EH-03 | Invalid login credentials | 401 | `AUTHENTICATION_FAILED` |
| EH-04 | Ticket not found | 404 | `NOT_FOUND` |
| EH-05 | Invalid status transition | 422 | `INVALID_STATUS_TRANSITION` |
| EH-06 | Edit closed ticket | 422 | `TICKET_NOT_EDITABLE` |
| EH-07 | Malformed JSON body | 400 | `VALIDATION_ERROR` |
| EH-08 | Unhandled server error | 500 | `INTERNAL_ERROR` |
| EH-09 | Error response includes `request_id` | All errors | Non-empty UUID |
| EH-10 | Production mode hides stack trace | 500 | No traceback in body |

### Frontend Error Handling

| Scenario | UI Expected |
|----------|-------------|
| 401 on API call | Redirect to login; session expired toast |
| 422 transition error | Inline alert with allowed transitions message |
| Field validation errors | Inline errors below fields |
| Network failure | User-friendly retry message |
| 500 error | Generic error toast |

---

## CSV Export Testing

CSV export has a strict security requirement (BR-09). It requires dedicated test coverage at the service and API layers.

| ID | Scenario | Expected |
|----|----------|----------|
| CSV-01 | User exports own created tickets | CSV contains only those tickets |
| CSV-02 | User is assignee but not creator | Ticket excluded from export |
| CSV-03 | User manipulates query params to expand scope | Server ignores; creator scope only |
| CSV-04 | User has zero created tickets | CSV with headers only; 200 OK |
| CSV-05 | Ticket updated before export | CSV reflects current field values |
| CSV-06 | Unauthenticated export | 401 |
| CSV-07 | CSV columns match contract | id, title, description, priority, status, assigned_user_email, created_by_email, created_at, updated_at |
| CSV-08 | Content-Type is `text/csv` | Response header verified |
| CSV-09 | Content-Disposition includes filename | `my-tickets-YYYY-MM-DD.csv` |
| CSV-10 | Rate limit exceeded | 429 `RATE_LIMITED` |

### CSV Test Data Setup

- Alice creates tickets A1, A2.
- Bob creates ticket B1 and is assigned to A1.
- Export as Alice: contains A1, A2 only — not B1.

---

## Search & Filter Testing

| ID | Scenario | Expected |
|----|----------|----------|
| SF-01 | Search title partial match | Matching tickets returned (case-insensitive) |
| SF-02 | Search with no matches | Empty results; not an error |
| SF-03 | Filter by status | Only matching status returned |
| SF-04 | Filter by priority | Only matching priority returned |
| SF-05 | Filter by assigned user | Only tickets assigned to user |
| SF-06 | Filter by created user | Only tickets created by user |
| SF-07 | Combined status + priority | Logical AND; correct intersection |
| SF-08 | Search + filter combined | Both criteria applied |
| SF-09 | Invalid status filter value | 400 `VALIDATION_ERROR` |
| SF-10 | Invalid user UUID in filter | 400 |
| SF-11 | Special characters in search (`%`, `_`, quotes) | Safe behaviour; no error (EC-16, QA-21) |
| SF-12 | Default ordering | Newest first (`-created_at`) |
| SF-13 | Clear filters restores full list | All tickets visible |
| SF-14 | Filter with pagination | Correct count and page content |

### Frontend Search UX Tests

| Scenario | Expected |
|----------|----------|
| Debounced search | API not called on every keystroke |
| URL params updated | Filters reflected in URL |
| Empty state shown | "No tickets match…" message |
| Pagination resets to page 1 | On filter change |

---

## Logging Verification

Logging is verified through manual and semi-automated inspection (not traditional unit tests).

| ID | Check | Method |
|----|-------|--------|
| LOG-01 | Logs are structured JSON in production mode | Manual: inspect container stdout |
| LOG-02 | `request_id` present in API error responses | API tests |
| LOG-03 | `request_id` present in log entries for same request | Manual: correlate response header with log |
| LOG-04 | Ticket created logged at INFO | Manual: trigger create; inspect log event |
| LOG-05 | Invalid transition logged at WARNING | Manual: trigger rejection |
| LOG-06 | Unhandled exception logged at ERROR with `exc_info` | Manual: trigger 500 in dev |
| LOG-07 | Passwords not in logs | Manual: login; inspect log output |
| LOG-08 | JWT tokens not in logs | Manual: authenticated request; inspect logs |
| LOG-09 | No `print()` statements in application code | Code review / lint |
| LOG-10 | Key operations identifiable by `event` field | Manual: review log schema |

### Logging Test Environment

- Run with production logging settings in Docker Compose.
- Use `docker compose logs backend` to inspect output.
- Record findings in `artifacts/test-results.md` during M-17.

---

## Manual Testing Checklist

Execute before milestone M-19 sign-off. Maps to QA-01–QA-22 in `acceptance-criteria.md`.

### Authentication

- [ ] **QA-01** Unauthenticated access to all protected routes denied
- [ ] Login with valid credentials succeeds
- [ ] Login with invalid credentials shows error
- [ ] Logout clears session; back button does not restore auth
- [ ] Session expiry redirects to login

### Ticket Management

- [ ] **QA-02** Create ticket happy path
- [ ] **QA-03** Create ticket validation failures
- [ ] **QA-08** Assign, reassign, self-assign, invalid user
- [ ] **QA-09** Priority update and invalid priority
- [ ] **QA-16** Edit ticket; terminal state blocked
- [ ] **QA-17** Created By and Created At immutable

### Workflow

- [ ] **QA-04** Full happy path: Open → In Progress → Resolved → Closed
- [ ] **QA-05** Cancel from Open
- [ ] **QA-06** Cancel from In Progress
- [ ] **QA-07** All invalid transitions rejected with meaningful UI message
- [ ] **QA-18** Direct API invalid transition rejected

### Comments

- [ ] **QA-10** Add and view comments
- [ ] **QA-11** Empty comment rejected
- [ ] Comment on closed ticket permitted

### Search, Filter, Pagination

- [ ] **QA-12** All filters and combined filters
- [ ] **QA-13** Pagination navigation
- [ ] **QA-21** Special character search safe

### CSV Export

- [ ] **QA-14** Export scope limited to creator
- [ ] **QA-15** Empty export behaviour

### Infrastructure

- [ ] **QA-19** Data persists after container restart
- [ ] **QA-20** No user management UI exists
- [ ] **QA-22** Concurrent transition handling
- [ ] Docker Compose full stack starts healthy
- [ ] README setup steps work from clean clone

### UI / UX (from `ui-flow.md`)

- [ ] Loading skeletons appear during fetches
- [ ] Empty states display correct messages
- [ ] Toast messages on success actions
- [ ] Confirmation dialog on cancel ticket
- [ ] Confirmation dialog on close ticket
- [ ] Mobile layout usable at 375px width
- [ ] Keyboard navigation through forms

---

## Regression Testing

### Policy

Every bug fix must include a regression test named:

```text
test_regression_<ticket-id>_<short-description>
```

### Regression Suite

The full automated test suite serves as the regression suite. CI runs on every push and pull request.

| Trigger | Suite |
|---------|-------|
| Every commit | Unit + API + frontend tests |
| Pre-merge | Full CI pipeline including lint, type check, build |
| Pre-release | Full automated suite + manual checklist |

### High-Risk Regression Areas

| Area | Why |
|------|-----|
| Workflow transitions | Easy to break with refactor |
| CSV export scope | Security-sensitive |
| Authentication | Gate for all features |
| Pagination + filters | Query logic complexity |
| Terminal state edit guard | Edge case prone |

### Baseline

- Record test counts and pass rate in `artifacts/test-results.md` at M-17.
- Any subsequent decrease in pass rate blocks release.

---

## Test Data Strategy

### Factories (Automated Tests)

| Factory | Creates |
|---------|---------|
| `UserFactory` | Users with unique emails |
| `TicketFactory` | Tickets with configurable status, priority, creator, assignee |
| `CommentFactory` | Comments on tickets |

### Seed Data (Manual / Integration)

Use `python manage.py seed_data` per `data-model.md`:

| Data | Purpose |
|------|---------|
| 4 users (alice, bob, carol, dave) | Auth and assignment scenarios |
| 6 tickets (one per status + unassigned) | Workflow and filter testing |
| Comments on active and closed tickets | Comment thread and terminal-state tests |

### Test Data Rules

| Rule | Detail |
|------|--------|
| Isolation | Each automated test creates its own data; no shared mutable state |
| No production data | Never test against production database |
| Known passwords | Documented in README for manual testing only |
| Idempotent seed | `get_or_create` by email; document reset procedure |

### Per-Scenario Data Requirements

| Scenario | Users | Tickets |
|----------|-------|---------|
| CSV export scope | alice (creator), bob (creator + assignee) | alice×2, bob×1, bob assigned to alice's ticket |
| Workflow matrix | any authenticated user | one ticket per starting state |
| Filter combination | multiple users | tickets varying status, priority, assignee, creator |
| Pagination | — | > 25 tickets (or mock count) |

---

## Test Environment

### Local Development

| Component | Configuration |
|-----------|---------------|
| Backend tests | `DJANGO_SETTINGS_MODULE=config.settings.test` |
| Database | PostgreSQL (Docker) or local PostgreSQL |
| Frontend tests | Vitest; MSW; no live API required |
| Celery | `CELERY_TASK_ALWAYS_EAGER=True` in test settings |

### CI Pipeline

```text
lint → type check → backend tests → frontend tests → build → migration check
```

| Step | Command (illustrative) |
|------|------------------------|
| Backend lint | `ruff check .` |
| Backend types | `mypy .` |
| Backend tests | `pytest --cov --cov-fail-under=80` |
| Frontend lint | `npm run lint` |
| Frontend tests | `npm run test -- --run` |
| Frontend build | `npm run build` |
| Migrations | `python manage.py makemigrations --check` |

### Docker Compose Test Environment

| Service | Purpose |
|---------|---------|
| `db` | PostgreSQL with test database |
| `backend` | Run tests and manual API verification |
| `frontend` | Manual UI testing |

### Environment Variables (Test)

- Use `.env.test` or CI secrets — never commit real credentials.
- `SECRET_KEY` unique to test environment.
- `DEBUG=False` when testing production error behaviour.

---

## Coverage Goals

| Area | Minimum Coverage | Measured By |
|------|-----------------|-------------|
| Services | 90% | pytest-cov |
| Selectors | 85% | pytest-cov |
| API views | 80% | pytest-cov |
| Serializers | 80% | pytest-cov |
| Models | 75% | pytest-cov |
| Frontend utils | 90% | Vitest coverage |
| Frontend features | 70% | Vitest coverage |
| **Overall backend** | **80%** | pytest-cov |
| **Overall frontend** | **70%** | Vitest coverage |

### Coverage Exclusions

- Migration files
- Settings modules
- `__init__.py`
- Auto-generated OpenAPI schema files

### Coverage Is a Floor

- 100% coverage with trivial assertions is not acceptable.
- Review uncovered lines in PR; justify or test.
- Workflow service and export service must have no uncovered branches.

---

## CI/CD Integration

| Gate | Blocks Merge |
|------|--------------|
| All unit tests pass | Yes |
| All API integration tests pass | Yes |
| All frontend tests pass | Yes |
| Lint clean | Yes |
| Type check clean | Yes |
| Coverage ≥ thresholds | Yes |
| `makemigrations --check` | Yes |
| Frontend build succeeds | Yes |

### Test Artifacts

| Artifact | Location |
|----------|----------|
| Coverage report | CI output / HTML report |
| Test results summary | `artifacts/test-results.md` |
| Failed test logs | CI logs |

---

## Defect Management

| Severity | Definition | Response |
|----------|------------|----------|
| **Critical** | Security flaw, data loss, workflow bypass, export scope leak | Block release; fix immediately |
| **High** | Core feature broken, no workaround | Block release |
| **Medium** | Feature partially broken; workaround exists | Fix before release or documented waiver |
| **Low** | Cosmetic, minor UX | Backlog |

### Defect → Test

Every fixed defect must have a corresponding regression test before closure.

---

## Risks and Limitations

| ID | Risk / Limitation | Impact | Mitigation |
|----|-------------------|--------|------------|
| TL-01 | No automated E2E browser tests in v1 | UI integration gaps | Comprehensive manual checklist; MSW frontend tests |
| TL-02 | Last-write-wins concurrent edits | Silent data loss | Document limitation; QA-22 manual test |
| TL-03 | Flat permission model untested for RBAC | Future RBAC may break assumptions | Document; add RBAC tests when scope changes |
| TL-04 | Performance not load-tested | Slowdown under high volume | Pagination enforced; index strategy in data model |
| TL-05 | Logging verification is manual | Missed log leaks | Checklist LOG-01–LOG-10; code review |
| TL-06 | CSV export not tested at very large volume | Timeout on huge exports | Accept for v1; monitor in production |
| TL-07 | Test DB may differ from production PostgreSQL version | Subtle SQL differences | Pin PostgreSQL version in CI and Docker |
| TL-08 | MSW mocks may drift from real API | False positive frontend tests | Contract tests against OpenAPI schema |
| TL-09 | Flaky tests erode confidence | CI noise | No sleeps; use deterministic waits; quarantine flaky tests |
| TL-10 | Insufficient workflow test coverage | Invalid transitions reach production | Parametrized matrix tests mandatory in CI |

---

## Critical Scenarios — Production Readiness Gate

**All scenarios below must pass before the application is considered production-ready.** These map to FR, BR, and QA requirements and constitute the minimum release bar.

### Authentication and Security

| # | Scenario | Ref |
|---|----------|-----|
| CR-01 | Unauthenticated request to any protected endpoint returns 401 | BR-01, QA-01 |
| CR-02 | Valid login returns JWT; token grants API access | QA-02 |
| CR-03 | Invalid credentials rejected without user enumeration | QA-01 |
| CR-04 | No user registration, update, or delete endpoints exist | BR-10, QA-20 |

### Ticket CRUD

| # | Scenario | Ref |
|---|----------|-----|
| CR-05 | Create ticket with title and description succeeds; status defaults to `open` | FR-01, QA-02 |
| CR-06 | Create ticket without title or description fails validation | FR-01, QA-03 |
| CR-07 | Paginated ticket list returns correct page size and count | FR-03, FR-29, QA-13 |
| CR-08 | Ticket detail returns all fields and comments | FR-04, FR-14 |
| CR-09 | Edit ticket updates fields and `updated_at` | FR-05, QA-16 |
| CR-10 | Edit `closed` or `cancelled` ticket rejected | DD-06, QA-16 |
| CR-11 | `created_by` and `created_at` cannot be modified | BR-03, QA-17 |

### Assignment and Priority

| # | Scenario | Ref |
|---|----------|-----|
| CR-12 | Assign and reassign ticket to valid user | FR-06, QA-08 |
| CR-13 | Assign to non-existent user fails | BR-11, QA-08 |
| CR-14 | Self-assignment succeeds | EC-08, QA-08 |
| CR-15 | Create and update priority with valid enum | FR-07, QA-09 |
| CR-16 | Ticket may be created without assignee | DD-05, EC-06 |

### Workflow State Machine

| # | Scenario | Ref |
|---|----------|-----|
| CR-17 | `open` → `in_progress` succeeds | FR-16, QA-04 |
| CR-18 | `in_progress` → `resolved` succeeds | FR-16, QA-04 |
| CR-19 | `resolved` → `closed` succeeds | FR-16, QA-04 |
| CR-20 | `open` → `cancelled` succeeds | FR-16, QA-05 |
| CR-21 | `in_progress` → `cancelled` succeeds | FR-16, QA-06 |
| CR-22 | `open` → `resolved` rejected by backend | FR-17, FR-18, QA-07 |
| CR-23 | `resolved` → `open` rejected | EC-02, QA-07 |
| CR-24 | `closed` → any status rejected | EC-03, QA-07 |
| CR-25 | `cancelled` → any status rejected | EC-04, QA-07 |
| CR-26 | Invalid transition shows meaningful frontend message | FR-19, QA-07 |
| CR-27 | Rejected transition does not change ticket status | BR-06, SM-12 |

### Comments

| # | Scenario | Ref |
|---|----------|-----|
| CR-28 | Add comment to ticket succeeds | FR-10, QA-10 |
| CR-29 | Empty comment rejected | EC-13, QA-11 |
| CR-30 | Comment on non-existent ticket fails | BR-08 |
| CR-31 | Comment on closed ticket permitted | DD-07 |
| CR-32 | Comments display with author and timestamp | FR-12, FR-14 |

### Search, Filter, and Pagination

| # | Scenario | Ref |
|---|----------|-----|
| CR-33 | Search by title returns partial matches | FR-20, QA-12 |
| CR-34 | Filter by status, priority, assigned user, created user | FR-21–FR-24, QA-12 |
| CR-35 | Combined filters return AND intersection | FR-25, QA-12 |
| CR-36 | Zero results show empty state (not error) | EC-10, QA-12 |
| CR-37 | Special characters in search handled safely | EC-16, QA-21 |
| CR-38 | Page beyond last returns empty results | EC-14, QA-13 |

### CSV Export

| # | Scenario | Ref |
|---|----------|-----|
| CR-39 | Export contains only tickets created by logged-in user | BR-09, FR-27, QA-14 |
| CR-40 | Tickets where user is only assignee are excluded | QA-14 |
| CR-41 | Export scope cannot be bypassed via request manipulation | CSV-03 |
| CR-42 | Export reflects current field values | FR-28, QA-14 |
| CR-43 | Export with zero tickets returns headers only | DD-12, QA-15 |

### Error Handling and API Contract

| # | Scenario | Ref |
|---|----------|-----|
| CR-44 | All errors follow standard envelope with `request_id` | NFR-18, EH-09 |
| CR-45 | Invalid transition returns 422 `INVALID_STATUS_TRANSITION` | EH-05 |
| CR-46 | Production errors do not expose stack traces | EH-10, S-08 |

### Infrastructure and Non-Functional

| # | Scenario | Ref |
|---|----------|-----|
| CR-47 | Data persists after container restart | NFR-05, QA-19 |
| CR-48 | Application runs via Docker Compose per README | NFR-04, NFR-08 |
| CR-49 | Health endpoints return 200 when healthy | api-contract |
| CR-50 | Full automated test suite passes in CI | NFR-23 |
| CR-51 | Coverage meets minimum thresholds | Coverage Goals |
| CR-52 | Structured logging verified (no secrets in logs) | NFR-20, LOG-07 |

---

## Requirement Traceability

| Document | Testing Link |
|----------|--------------|
| FR-01–FR-30 | Critical scenarios CR-05–CR-43 |
| BR-01–BR-11 | Critical scenarios CR-01–CR-04, CR-11, CR-13, CR-39 |
| EC-01–EC-17 | State machine, validation, search, export scenarios |
| QA-01–QA-22 | Manual testing checklist |
| NFR-17–NFR-23 | Validation, error handling, CI gates |

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| `acceptance-criteria.md` | Detailed acceptance criteria and QA scenario steps |
| `implementation-plan.md` | M-17 milestone executes this strategy |
| `artifacts/test-results.md` | Records test execution outcomes |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-07-20 | Development Team | Initial test strategy |

---

*Document status: Approved for implementation (M-17). All CR-01–CR-52 scenarios must pass before production release.*
