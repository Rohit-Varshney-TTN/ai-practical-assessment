# Implementation Plan

## Purpose

This document is the execution roadmap for the internal **Support Ticket Management System**. It breaks approved requirements from `requirements-analysis.md` and acceptance conditions from `acceptance-criteria.md` into small, incremental milestones that build on one another.

**This is a planning document only.** It does not define APIs, database schema, or implementation code.

## Reference Documents

| Document                     | Role                                                     |
| ---------------------------- | -------------------------------------------------------- |
| `requirements-analysis.md` | Functional and non-functional requirements (FR, NFR, BR) |
| `acceptance-criteria.md`   | Testable acceptance criteria and QA scenarios            |
| `design-notes.md`          | Design decisions (to be completed during design phase)   |
| `api-contract.md`          | API contract (to be completed during design phase)       |
| `data-model.md`            | Data model (to be completed during design phase)         |
| `.cursor/rules/`           | Engineering standards and conventions                    |

## Planning Assumptions

| ID    | Assumption                                                                                                               |
| ----- | ------------------------------------------------------------------------------------------------------------------------ |
| PA-01 | Development follows layered architecture: API → Services → Selectors → Models                                         |
| PA-02 | Business logic resides in services, not views or serializers                                                             |
| PA-03 | New tickets are created with status**Open**                                                                        |
| PA-04 | All authenticated internal users share equal permissions until roles are defined                                         |
| PA-05 | Open questions marked**[PENDING]** in requirements must be resolved before the affected milestone begins           |
| PA-06 | Each milestone produces a shippable, verifiable increment                                                                |
| PA-07 | Git workflow follows Conventional Commits; branches named`feature/<ticket>-<summary>` or `cursor/<ticket>-<summary>` |

## Open Questions — Resolution Schedule

Resolve before the stated milestone to avoid rework.

| OQ    | Topic                                | Resolve Before |
| ----- | ------------------------------------ | -------------- |
| OQ-01 | Priority enumeration and default     | M-06           |
| OQ-02 | Ticket list visibility rules         | M-09           |
| OQ-03 | Edit/assign/status permissions       | M-08           |
| OQ-04 | Unassigned tickets allowed           | M-06           |
| OQ-05 | Terminal state edit rules            | M-08           |
| OQ-06 | Comments on Closed/Cancelled tickets | M-08           |
| OQ-07 | Title search semantics               | M-14           |
| OQ-08 | Combinable filters                   | M-14           |
| OQ-09 | Pagination defaults and maximum      | M-09           |
| OQ-10 | CSV export columns                   | M-15           |
| OQ-11 | Empty export behavior                | M-15           |
| OQ-12 | Field length limits                  | M-06           |
| OQ-14 | Authentication mechanism             | M-05           |

---

## Roadmap Overview

```
M-01 ──► M-02 ──► M-03 ──► M-04 ──► M-05
                                      │
                    ┌─────────────────┘
                    ▼
         M-06 ──► M-07 ──► M-08 ──► M-09 ──► M-10
                                                │
                    ┌───────────────────────────┘
                    ▼
    M-11 ──► M-12 ──► M-13 ──► M-14 ──► M-15 ──► M-16
                                                    │
                    ┌───────────────────────────────┘
                    ▼
         M-17 ──► M-18 ──► M-19
```

| Phase                              | Milestones       | Theme                             |
| ---------------------------------- | ---------------- | --------------------------------- |
| 1. Development Environment Setup   | M-01             | Tooling, repo, env templates      |
| 2. Backend Project Initialization  | M-02             | Django project scaffold           |
| 3. Frontend Project Initialization | M-03             | React/Vite scaffold               |
| 4. Database Configuration          | M-04             | PostgreSQL, migrations foundation |
| 5. Authentication & Seed Data      | M-05             | Login, pre-populated users        |
| 6. Core Models                     | M-06             | Ticket, Comment domain models     |
| 7. Business Logic                  | M-07, M-08       | Selectors, services, workflow     |
| 8. REST APIs                       | M-09, M-10       | Ticket and comment endpoints      |
| 9. Frontend Development            | M-11, M-12, M-13 | UI for auth, tickets, comments    |
| 10. Search & Filtering             | M-14             | Search, filters, pagination       |
| 11. CSV Export                     | M-15             | Creator-scoped export             |
| 12. Logging & Error Handling       | M-16             | Structured logs, error envelope   |
| 13. Testing                        | M-17             | Test suite completion, CI         |
| 14. Dockerization                  | M-18             | Full Docker Compose stack         |
| 15. Documentation & Final Review   | M-19             | Docs, acceptance sign-off         |

---

## Phase 1: Development Environment Setup

### Milestone M-01: Repository and Development Environment Foundation

| Attribute                  | Detail                                                                                                                                                                                   |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Establish the monorepo structure, developer tooling, environment templates, and local workflow conventions so all subsequent milestones have a consistent foundation.                    |
| **Features Covered** | NFR-08 (easy local deploy — foundation), NFR-22 (environment variables — templates)                                                                                                    |
| **Deliverables**     | Monorepo directory layout;`.env.example`; `.gitignore`; dependency manifest placeholders; Makefile or documented scripts; editor/linter config; branch naming conventions documented |
| **Dependencies**     | Approved requirements;`.cursor/rules/` in place                                                                                                                                        |
| **Risks**            | Inconsistent folder structure across backend/frontend causes integration friction later                                                                                                  |

#### Files Likely Created or Modified

| Path                                            | Action                                   |
| ----------------------------------------------- | ---------------------------------------- |
| `README.md`                                   | Modify — add setup section placeholders |
| `.env.example`                                | Create                                   |
| `.gitignore`                                  | Create                                   |
| `backend/`                                    | Create — directory scaffold             |
| `frontend/`                                   | Create — directory scaffold             |
| `docker/`                                     | Create — directory scaffold             |
| `Makefile` or `scripts/`                    | Create — dev helper commands            |
| `pyproject.toml` or `backend/requirements/` | Create — placeholder                    |
| `frontend/package.json`                       | Create — placeholder                    |

#### Expected Outcome

Developers can clone the repository, understand the project layout, copy `.env.example` to `.env`, and follow documented conventions. No application runtime yet.

#### Verification Steps Before Proceeding

- [ ] Repository structure matches conventions in `.cursor/rules/project.mdc`
- [ ] `.env.example` lists all anticipated variables without secrets
- [ ] `.gitignore` excludes `.env`, `node_modules`, `__pycache__`, build artifacts
- [ ] README references requirements and implementation plan
- [ ] No secrets committed

#### Validation Strategy

Manual review of repository structure against project standards.

#### Testing Strategy

Not applicable at this milestone.

#### Definition of Done

- [ ] Directory scaffold committed
- [ ] Environment template and gitignore in place
- [ ] README updated with project overview and structure
- [ ] Team agrees on branch and commit conventions

#### Suggested Git Commit Message

```
chore: initialize repository structure and development environment
```

---

## Phase 2: Backend Project Initialization

### Milestone M-02: Django Project Scaffolding

| Attribute                  | Detail                                                                                                                                                                                                       |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Objective**        | Initialize the Django 5 project with DRF, split settings, and layered app structure ready for domain development.                                                                                            |
| **Features Covered** | NFR-01, NFR-09, NFR-10, NFR-16                                                                                                                                                                               |
| **Deliverables**     | Django project under`backend/config/`; `INSTALLED_APPS` structure; DRF installed; settings split (`base`, `development`, `test`, `production`); health check placeholder; `manage.py` runnable |
| **Dependencies**     | M-01                                                                                                                                                                                                         |
| **Risks**            | Settings not split early leads to environment-specific bugs later                                                                                                                                            |

#### Files Likely Created or Modified

| Path                                       | Action                   |
| ------------------------------------------ | ------------------------ |
| `backend/manage.py`                      | Create                   |
| `backend/config/settings/base.py`        | Create                   |
| `backend/config/settings/development.py` | Create                   |
| `backend/config/settings/test.py`        | Create                   |
| `backend/config/settings/production.py`  | Create                   |
| `backend/config/urls.py`                 | Create                   |
| `backend/config/wsgi.py`                 | Create                   |
| `backend/config/asgi.py`                 | Create                   |
| `backend/requirements/base.txt`          | Create                   |
| `backend/requirements/dev.txt`           | Create                   |
| `backend/apps/`                          | Create — apps container |

#### Expected Outcome

`python manage.py check` passes locally. Django development server starts (without database dependency if not yet configured). Project structure supports layered apps per `.cursor/rules/backend.mdc`.

#### Verification Steps Before Proceeding

- [ ] `python manage.py check` exits with no errors
- [ ] Settings module switches via `DJANGO_SETTINGS_MODULE`
- [ ] DRF is registered in `INSTALLED_APPS`
- [ ] No business logic or domain models yet

#### Validation Strategy

Run `manage.py check`; confirm settings import correctly per environment.

#### Testing Strategy

Smoke test: Django system check passes.

#### Definition of Done

- [ ] Django project scaffold committed
- [ ] DRF configured at project level
- [ ] Settings split by environment
- [ ] Requirements files pin core dependencies

#### Suggested Git Commit Message

```
chore(backend): scaffold Django project with DRF and split settings
```

---

## Phase 3: Frontend Project Initialization

### Milestone M-03: React and Vite Scaffolding

| Attribute                  | Detail                                                                                                                                                             |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Objective**        | Initialize the React 19 frontend with Vite, routing shell, API client placeholder, and feature-based folder structure.                                             |
| **Features Covered** | NFR-02, NFR-14                                                                                                                                                     |
| **Deliverables**     | Vite + React project;`src/` folder structure per `.cursor/rules/frontend.mdc`; router shell; API client module placeholder; ESLint configured; dev server runs |
| **Dependencies**     | M-01                                                                                                                                                               |
| **Risks**            | Missing path aliases or env variable convention causes rework during API integration                                                                               |

#### Files Likely Created or Modified

| Path                            | Action                |
| ------------------------------- | --------------------- |
| `frontend/package.json`       | Create                |
| `frontend/vite.config.ts`     | Create                |
| `frontend/tsconfig.json`      | Create                |
| `frontend/index.html`         | Create                |
| `frontend/src/main.tsx`       | Create                |
| `frontend/src/routes/`        | Create                |
| `frontend/src/api/client.ts`  | Create — placeholder |
| `frontend/src/components/ui/` | Create — directory   |
| `frontend/src/features/`      | Create — directory   |
| `frontend/src/layouts/`       | Create — directory   |

#### Expected Outcome

`npm run dev` starts the Vite dev server. Application renders a placeholder layout. No API integration yet.

#### Verification Steps Before Proceeding

- [ ] `npm run dev` starts without errors
- [ ] `npm run build` succeeds
- [ ] Folder structure matches frontend rules
- [ ] `VITE_API_URL` documented in `.env.example`

#### Validation Strategy

Manual smoke test of dev server and production build.

#### Testing Strategy

Confirm build pipeline runs; test framework setup deferred to M-17.

#### Definition of Done

- [ ] Frontend scaffold committed
- [ ] Router shell renders
- [ ] API client placeholder exists
- [ ] Build succeeds

#### Suggested Git Commit Message

```
chore(frontend): scaffold React 19 application with Vite
```

---

## Phase 4: Database Configuration

### Milestone M-04: PostgreSQL Integration and Migration Foundation

| Attribute                  | Detail                                                                                                                             |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Connect Django to PostgreSQL, enable migrations workflow, and verify database connectivity and persistence.                        |
| **Features Covered** | NFR-03, NFR-05, NFR-06                                                                                                             |
| **Deliverables**     | PostgreSQL database configuration via environment variables; initial migration workflow verified; database connection health check |
| **Dependencies**     | M-02; running PostgreSQL instance (local or container)                                                                             |
| **Risks**            | Database not available in CI early causes migration issues later                                                                   |

#### Files Likely Created or Modified

| Path                                                 | Action                                                    |
| ---------------------------------------------------- | --------------------------------------------------------- |
| `backend/config/settings/base.py`                  | Modify — database config                                 |
| `.env.example`                                     | Modify — database variables                              |
| `docker-compose.yml`                               | Modify — add database service (optional early container) |
| `backend/config/health/` or health endpoint module | Create — DB connectivity check placeholder               |

#### Expected Outcome

Django connects to PostgreSQL. `manage.py migrate` runs successfully (even if no domain migrations yet). Data persists across application restarts.

#### Verification Steps Before Proceeding

- [ ] `manage.py migrate` completes without error
- [ ] Database connection verified via health check or Django shell
- [ ] Restart application; connection still works
- [ ] Database credentials read from environment only

#### Validation Strategy

Run migrations; restart service; confirm database reachable.

#### Testing Strategy

Smoke test database connectivity in development environment.

#### Definition of Done

- [ ] PostgreSQL configured and connected
- [ ] Migration command works
- [ ] Environment variables documented
- [ ] Persistence verified across restart

#### Suggested Git Commit Message

```
chore(backend): configure PostgreSQL and migration foundation
```

---

## Phase 5: Authentication & Seed Data

### Milestone M-05: Authentication and Development Seed Data

| Attribute                  | Detail                                                                                                                                                                                                 |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Objective**        | Implement authentication against pre-populated user records and provide seed data for local development and testing. No user management features.                                                      |
| **Features Covered** | BR-01, BR-10, NFR-07; supports all FR (authentication prerequisite)                                                                                                                                    |
| **Deliverables**     | Authentication mechanism (per OQ-14 decision); login endpoint; token/session handling; seed command with representative users; seed tickets placeholder (optional at this stage); authentication tests |
| **Dependencies**     | M-04;**OQ-14 resolved**                                                                                                                                                                          |
| **Risks**            | Building user management by accident (scope creep); weak auth defaults                                                                                                                                 |

#### Files Likely Created or Modified

| Path                                                    | Action                               |
| ------------------------------------------------------- | ------------------------------------ |
| `backend/apps/users/` or `backend/apps/accounts/`   | Create — user model reference, auth |
| `backend/apps/users/management/commands/seed_data.py` | Create                               |
| `backend/config/settings/base.py`                     | Modify — auth config                |
| `backend/apps/users/api/`                             | Create — login views                |
| `backend/apps/users/tests/`                           | Create                               |
| `frontend/src/features/auth/`                         | Create — placeholder for M-11       |
| `.env.example`                                        | Modify — auth-related variables     |

#### Expected Outcome

Developers can seed the database with test users. Authenticated requests succeed; unauthenticated requests to protected resources are rejected (BR-01). No user create/update/delete endpoints exist (BR-10).

#### Verification Steps Before Proceeding

- [ ] Seed command populates users successfully
- [ ] Login works for seeded user
- [ ] Unauthenticated access to protected endpoint returns 401
- [ ] No user management UI or API exists
- [ ] QA-01 scenarios pass for authentication

#### Validation Strategy

Execute QA-01 from `acceptance-criteria.md`. Manual login test.

#### Testing Strategy

- Unit tests: authentication success and failure
- API tests: protected endpoint requires auth
- Verify seed data is idempotent or documented as reset-required

#### Definition of Done

- [ ] Authentication mechanism implemented
- [ ] Seed data command works
- [ ] BR-01 and BR-10 verified
- [ ] Tests pass for auth flows

#### Suggested Git Commit Message

```
feat(auth): add authentication and development seed data
```

---

## Phase 6: Core Models

### Milestone M-06: Domain Models and Initial Migrations

| Attribute                  | Detail                                                                                                                                                                                  |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Define core domain models for tickets and comments with required fields, constraints, and initial migrations.                                                                           |
| **Features Covered** | FR-02, FR-11, FR-12, FR-13; BR-02, BR-03, BR-04, BR-11                                                                                                                                  |
| **Deliverables**     | Ticket model with all required fields; Comment model; model constraints; custom managers if needed (e.g., soft filters); initial migrations; model unit tests;`data-model.md` updated |
| **Dependencies**     | M-05;**OQ-01, OQ-04, OQ-12 resolved**                                                                                                                                             |
| **Risks**            | Priority enum or field constraints wrong due to unresolved OQ-01; migration irreversibility                                                                                             |

#### Files Likely Created or Modified

| Path                                          | Action                       |
| --------------------------------------------- | ---------------------------- |
| `backend/apps/tickets/models/`              | Create                       |
| `backend/apps/tickets/migrations/`          | Create                       |
| `backend/apps/tickets/tests/test_models.py` | Create                       |
| `backend/apps/tickets/admin.py`             | Create — basic registration |
| `data-model.md`                             | Modify — document entities  |

#### Expected Outcome

Migrations apply cleanly. Tickets and comments can be created via Django shell or admin. Required fields enforced at database/model level. Created By and Created At are system-managed.

#### Verification Steps Before Proceeding

- [ ] `manage.py makemigrations` and `migrate` succeed
- [ ] Ticket requires title and description (BR-02)
- [ ] Comment cannot exist without ticket (BR-07, BR-08)
- [ ] New ticket defaults to Open status (PA-03)
- [ ] `data-model.md` reflects entity definitions

#### Validation Strategy

Model unit tests; Django admin or shell manual creation tests.

#### Testing Strategy

- Model tests: required fields, constraints, default status
- Test comment–ticket relationship integrity
- Test invalid priority/status values rejected

#### Definition of Done

- [ ] Ticket and Comment models migrated
- [ ] Constraints and defaults verified
- [ ] Model tests pass
- [ ] `data-model.md` updated

#### Suggested Git Commit Message

```
feat(tickets): add ticket and comment domain models
```

---

## Phase 7: Business Logic

### Milestone M-07: Selectors and Read Logic

| Attribute                  | Detail                                                                                                                                            |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Implement read-only selectors for tickets and comments with optimized queries.                                                                    |
| **Features Covered** | FR-03, FR-04, FR-14 (read side); supports FR-08, FR-20–FR-25                                                                                     |
| **Deliverables**     | Ticket selectors (list, detail, by filters); comment selectors; query optimization (`select_related`/`prefetch_related`); selector unit tests |
| **Dependencies**     | M-06                                                                                                                                              |
| **Risks**            | N+1 queries if selectors not optimized early                                                                                                      |

#### Files Likely Created or Modified

| Path                                             | Action |
| ------------------------------------------------ | ------ |
| `backend/apps/tickets/selectors/`              | Create |
| `backend/apps/tickets/tests/test_selectors.py` | Create |

#### Expected Outcome

Selectors return correct querysets for list, detail, and filter scenarios. No write logic in selectors. Read operations are optimized for related user data.

#### Verification Steps Before Proceeding

- [ ] Selectors return expected tickets for filter criteria
- [ ] Ticket detail selector includes comments
- [ ] No `.save()` or write operations in selectors
- [ ] Selector tests pass

#### Validation Strategy

Unit tests with factory-created data covering list, detail, and filter cases.

#### Testing Strategy

- Selector unit tests with `pytest`/`factory_boy`
- `assertNumQueries` on list and detail selectors

#### Definition of Done

- [ ] All read paths implemented in selectors
- [ ] Tests pass with query count assertions
- [ ] No business write logic in selectors

#### Suggested Git Commit Message

```
feat(tickets): add selectors for ticket and comment read operations
```

---

### Milestone M-08: Services, Workflow, and Write Logic

| Attribute                  | Detail                                                                                                                                                                                                       |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Objective**        | Implement service layer for ticket creation, updates, assignment, priority changes, status transitions, and comment creation. Enforce workflow rules in services.                                            |
| **Features Covered** | FR-01, FR-05, FR-06, FR-07, FR-10, FR-15–FR-18; BR-04, BR-05, BR-06                                                                                                                                         |
| **Deliverables**     | Ticket services (create, update, assign, transition status); comment service (create); workflow transition validation; domain exceptions; service unit tests covering all allowed and disallowed transitions |
| **Dependencies**     | M-07;**OQ-03, OQ-05, OQ-06 resolved**                                                                                                                                                                  |
| **Risks**            | Workflow logic in views/serializers instead of services; terminal state behavior ambiguous                                                                                                                   |

#### Files Likely Created or Modified

| Path                                            | Action                                |
| ----------------------------------------------- | ------------------------------------- |
| `backend/apps/tickets/services/`              | Create                                |
| `backend/apps/tickets/exceptions.py`          | Create                                |
| `backend/apps/tickets/tests/test_services.py` | Create                                |
| `design-notes.md`                             | Modify — document workflow decisions |

#### Expected Outcome

All write operations and workflow enforcement live in services. Invalid transitions raise domain exceptions. Allowed transitions succeed and update `updated_at`. Business logic is absent from views and serializers.

#### Verification Steps Before Proceeding

- [ ] All five allowed transitions succeed (S-16.1 through S-16.5)
- [ ] All documented invalid transitions fail (F-17.1 through F-17.9)
- [ ] Ticket creation sets Open status, Created By, timestamps (FR-01, FR-02)
- [ ] Comment creation requires valid ticket and non-empty message
- [ ] Service tests achieve ≥ 90% coverage target

#### Validation Strategy

Execute workflow success and failure scenarios from `acceptance-criteria.md` at service layer.

#### Testing Strategy

- Service unit tests: happy paths for create, update, assign, priority, comment
- Workflow matrix tests: parametrized allowed/denied transitions
- Regression tests for edge cases EC-01 through EC-09

#### Definition of Done

- [ ] All write operations implemented in services
- [ ] Workflow transition matrix fully tested
- [ ] Domain exceptions defined
- [ ] No business logic in API layer
- [ ] `design-notes.md` updated with workflow decisions

#### Suggested Git Commit Message

```
feat(tickets): add service layer with workflow enforcement
```

---

## Phase 8: REST APIs

### Milestone M-09: Ticket REST API

| Attribute                  | Detail                                                                                                                                                     |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Expose ticket CRUD, assignment, priority, status transition, and paginated list via RESTful endpoints delegating to services and selectors.                |
| **Features Covered** | FR-01–FR-07, FR-15–FR-18, FR-29, FR-30; BR-01–BR-06                                                                                                     |
| **Deliverables**     | Ticket serializers (input/output); ticket views/viewsets; pagination; permissions; URL routing; API tests;`api-contract.md` updated for ticket endpoints |
| **Dependencies**     | M-08;**OQ-02, OQ-09 resolved**                                                                                                                       |
| **Risks**            | Business logic leaking into serializers; inconsistent error responses                                                                                      |

#### Files Likely Created or Modified

| Path                                        | Action                        |
| ------------------------------------------- | ----------------------------- |
| `backend/apps/tickets/api/serializers/`   | Create                        |
| `backend/apps/tickets/api/views/`         | Create                        |
| `backend/apps/tickets/api/urls.py`        | Create                        |
| `backend/apps/tickets/api/permissions.py` | Create                        |
| `backend/apps/tickets/api/pagination.py`  | Create                        |
| `backend/apps/tickets/tests/api/`         | Create                        |
| `backend/config/urls.py`                  | Modify — include ticket URLs |
| `api-contract.md`                         | Modify — ticket endpoints    |

#### Expected Outcome

Authenticated users can create, list (paginated), retrieve, update, assign, and transition tickets via API. Invalid transitions return consistent error responses. Serializers validate input and delegate to services.

#### Verification Steps Before Proceeding

- [ ] QA-02, QA-03, QA-04, QA-05, QA-06, QA-07 pass via API
- [ ] QA-08, QA-09, QA-13, QA-16, QA-17, QA-18 pass via API
- [ ] Pagination works (FR-29, FR-30)
- [ ] `api-contract.md` documents ticket endpoints
- [ ] Invalid transitions rejected with clear errors (FR-18)

#### Validation Strategy

Run API-level QA scenarios from `acceptance-criteria.md`.

#### Testing Strategy

- API integration tests for all ticket endpoints
- Permission tests (authenticated vs unauthenticated)
- Pagination tests including beyond-last-page (EC-14)
- Workflow rejection tests (QA-07, QA-18)

#### Definition of Done

- [ ] Ticket API complete and tested
- [ ] Pagination implemented
- [ ] Consistent error responses for validation and workflow failures
- [ ] `api-contract.md` updated

#### Suggested Git Commit Message

```
feat(api): add ticket REST endpoints with pagination and workflow
```

---

### Milestone M-10: Comment REST API

| Attribute                  | Detail                                                                                   |
| -------------------------- | ---------------------------------------------------------------------------------------- |
| **Objective**        | Expose comment creation and retrieval via RESTful endpoints on tickets.                  |
| **Features Covered** | FR-10–FR-14; BR-07, BR-08                                                               |
| **Deliverables**     | Comment serializers; nested or sub-resource views; API tests;`api-contract.md` updated |
| **Dependencies**     | M-09                                                                                     |
| **Risks**            | Comments created without ticket reference; missing auth on comment endpoints             |

#### Files Likely Created or Modified

| Path                                                | Action                        |
| --------------------------------------------------- | ----------------------------- |
| `backend/apps/tickets/api/serializers/`           | Modify — comment serializers |
| `backend/apps/tickets/api/views/`                 | Modify — comment views       |
| `backend/apps/tickets/tests/api/test_comments.py` | Create                        |
| `api-contract.md`                                 | Modify — comment endpoints   |

#### Expected Outcome

Authenticated users can add comments to tickets and view comments as part of ticket detail. Empty comments and orphan comments are rejected.

#### Verification Steps Before Proceeding

- [ ] QA-10, QA-11 pass via API
- [ ] Comments appear on ticket detail (FR-14)
- [ ] Comment requires non-empty message (EC-13)
- [ ] Comment requires valid ticket (F-13.1, F-13.2)

#### Validation Strategy

Execute comment QA scenarios; verify ticket detail includes comments.

#### Testing Strategy

- API tests: create comment, list comments, validation failures
- Test comments on tickets in various statuses (per OQ-06 decision)

#### Definition of Done

- [ ] Comment API complete and tested
- [ ] `api-contract.md` updated
- [ ] All FR-10 through FR-14 acceptance criteria met at API layer

#### Suggested Git Commit Message

```
feat(api): add comment endpoints for ticket collaboration
```

---

## Phase 9: Frontend Development

### Milestone M-11: Authentication UI and Application Shell

| Attribute                  | Detail                                                                                                                            |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Build login flow, auth state management, protected routes, and application layout shell.                                          |
| **Features Covered** | BR-01; prerequisite for all frontend FR                                                                                           |
| **Deliverables**     | Login page; auth context/hook; API client auth interceptor; protected route guard; app layout (navigation shell); logout handling |
| **Dependencies**     | M-05, M-03                                                                                                                        |
| **Risks**            | Token storage security; auth state desync on refresh                                                                              |

#### Files Likely Created or Modified

| Path                                   | Action                        |
| -------------------------------------- | ----------------------------- |
| `frontend/src/features/auth/`        | Create — components, hooks   |
| `frontend/src/api/client.ts`         | Modify — auth interceptor    |
| `frontend/src/routes/`               | Modify — guards, auth routes |
| `frontend/src/layouts/AppLayout.tsx` | Create                        |
| `frontend/src/pages/LoginPage.tsx`   | Create                        |

#### Expected Outcome

Users can log in, access protected routes, and log out. Unauthenticated users are redirected to login. Layout shell is ready for feature pages.

#### Verification Steps Before Proceeding

- [ ] Login with seeded user succeeds
- [ ] Unauthenticated access redirects to login
- [ ] Logout clears session/token
- [ ] Layout renders with navigation placeholder

#### Validation Strategy

Manual UI walkthrough of login, protected route, and logout.

#### Testing Strategy

- Component tests for login form validation
- Hook tests for auth state
- Integration test with mocked API

#### Definition of Done

- [ ] Auth UI complete
- [ ] Protected routing works
- [ ] API client attaches auth credentials
- [ ] Tests pass

#### Suggested Git Commit Message

```
feat(frontend): add authentication UI and application shell
```

---

### Milestone M-12: Ticket Management UI

| Attribute                  | Detail                                                                                                                                                                            |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Build ticket list, detail, create, and edit views with assignment and priority controls.                                                                                          |
| **Features Covered** | FR-01–FR-07, FR-29; UI portion of FR-15                                                                                                                                          |
| **Deliverables**     | Ticket list page (paginated); ticket detail page; create ticket form; edit ticket form; assignment selector; priority selector; loading and error states; presentation components |
| **Dependencies**     | M-09, M-11                                                                                                                                                                        |
| **Risks**            | Data fetching in presentation components; missing pagination UX                                                                                                                   |

#### Files Likely Created or Modified

| Path                                        | Action                                  |
| ------------------------------------------- | --------------------------------------- |
| `frontend/src/features/tickets/`          | Create — components, hooks, api, types |
| `frontend/src/pages/TicketListPage.tsx`   | Create                                  |
| `frontend/src/pages/TicketDetailPage.tsx` | Create                                  |
| `frontend/src/pages/CreateTicketPage.tsx` | Create                                  |
| `frontend/src/components/ui/`             | Modify — shared form components        |

#### Expected Outcome

Users can create tickets, browse paginated list, view details, edit tickets, assign users, and update priority through the UI.

#### Verification Steps Before Proceeding

- [ ] QA-02, QA-03, QA-08, QA-09, QA-13, QA-16 pass in UI
- [ ] Pagination controls work (FR-29)
- [ ] Forms show validation errors from API
- [ ] UI components are presentation-focused; logic in hooks

#### Validation Strategy

Manual execution of ticket management QA scenarios in browser.

#### Testing Strategy

- Component tests for forms and list rendering
- Hook tests for ticket data fetching
- User interaction tests for create and edit flows

#### Definition of Done

- [ ] Ticket CRUD UI complete
- [ ] Pagination works in UI
- [ ] Validation errors displayed
- [ ] Tests pass

#### Suggested Git Commit Message

```
feat(frontend): add ticket list, detail, and create/edit views
```

---

### Milestone M-13: Workflow and Comments UI

| Attribute                  | Detail                                                                                                                                                                |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Build status transition controls with validation messaging and comment collaboration UI on ticket detail.                                                             |
| **Features Covered** | FR-10–FR-14, FR-15–FR-19                                                                                                                                            |
| **Deliverables**     | Status transition UI (only valid options or clear error on invalid); comment list component; add comment form; workflow error messages; chronological comment display |
| **Dependencies**     | M-10, M-12                                                                                                                                                            |
| **Risks**            | Invalid transitions not surfaced clearly (FR-19); UI allows disallowed transitions without feedback                                                                   |

#### Files Likely Created or Modified

| Path                                                              | Action                        |
| ----------------------------------------------------------------- | ----------------------------- |
| `frontend/src/features/tickets/components/StatusTransition.tsx` | Create                        |
| `frontend/src/features/tickets/components/CommentList.tsx`      | Create                        |
| `frontend/src/features/tickets/components/AddCommentForm.tsx`   | Create                        |
| `frontend/src/features/tickets/hooks/`                          | Modify                        |
| `ui-flow.md`                                                    | Modify — document user flows |

#### Expected Outcome

Users can transition ticket status through allowed paths, see meaningful errors on invalid transitions, and add/view comments on ticket detail.

#### Verification Steps Before Proceeding

- [ ] QA-04, QA-05, QA-06, QA-07 pass in UI
- [ ] QA-10, QA-11 pass in UI
- [ ] Invalid transition shows meaningful message (FR-19, AC-19.1)
- [ ] `ui-flow.md` updated with workflow and comment flows

#### Validation Strategy

Execute full workflow QA scenarios including all invalid transitions in UI.

#### Testing Strategy

- Component tests for status transition and comment form
- Test error message display on invalid transition
- User interaction tests for comment submission

#### Definition of Done

- [ ] Workflow UI complete with validation messaging
- [ ] Comments UI complete
- [ ] FR-15 through FR-19 and FR-10 through FR-14 met in UI
- [ ] `ui-flow.md` updated

#### Suggested Git Commit Message

```
feat(frontend): add workflow transitions and comment collaboration UI
```

---

## Phase 10: Search & Filtering

### Milestone M-14: Search, Filter, and Combined Query UI

| Attribute                  | Detail                                                                                                                                                                 |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Implement backend filter support and frontend search/filter UI with combinable criteria and paginated results.                                                         |
| **Features Covered** | FR-08, FR-20–FR-25                                                                                                                                                    |
| **Deliverables**     | Backend filter backend for title, status, priority, assigned user, created user; frontend search/filter bar; combined filter support; empty state UI; filter API tests |
| **Dependencies**     | M-09, M-12;**OQ-07, OQ-08 resolved**                                                                                                                             |
| **Risks**            | Search injection; poor UX on zero results; filter state lost on pagination                                                                                             |

#### Files Likely Created or Modified

| Path                                                           | Action                      |
| -------------------------------------------------------------- | --------------------------- |
| `backend/apps/tickets/api/filters.py`                        | Create                      |
| `backend/apps/tickets/selectors/`                            | Modify — filter parameters |
| `backend/apps/tickets/tests/api/test_filters.py`             | Create                      |
| `frontend/src/features/tickets/components/TicketFilters.tsx` | Create                      |
| `frontend/src/features/tickets/hooks/useTicketFilters.ts`    | Create                      |
| `api-contract.md`                                            | Modify — filter parameters |

#### Expected Outcome

Users can search by title and filter by status, priority, assigned user, and created user. Filters can be combined. Zero results show empty state. Special characters in search are handled safely (EC-16).

#### Verification Steps Before Proceeding

- [ ] QA-12 and QA-21 pass
- [ ] Combined filters return correct results (S-25.1, S-25.2)
- [ ] Empty results show empty state (EC-10)
- [ ] Filters persist across pagination navigation

#### Validation Strategy

Execute search and filter QA scenarios; test special character input.

#### Testing Strategy

- API tests for each filter and combined filters
- API test for special characters in title search
- Frontend component tests for filter UI and empty state

#### Definition of Done

- [ ] All FR-20 through FR-25 acceptance criteria met
- [ ] `api-contract.md` documents filter parameters
- [ ] Tests pass

#### Suggested Git Commit Message

```
feat: add ticket search, filtering, and combined query support
```

---

## Phase 11: CSV Export

### Milestone M-15: Creator-Scoped CSV Export

| Attribute                  | Detail                                                                                                    |
| -------------------------- | --------------------------------------------------------------------------------------------------------- |
| **Objective**        | Implement CSV export of tickets limited to those created by the authenticated user, enforced server-side. |
| **Features Covered** | FR-09, FR-26–FR-28; BR-09, S-04                                                                          |
| **Deliverables**     | Export endpoint; export service; CSV response formatting; frontend export button; export scope tests      |
| **Dependencies**     | M-09, M-12;**OQ-10, OQ-11 resolved**                                                                |
| **Risks**            | Export scope bypass via parameter manipulation; large export performance (P-04)                           |

#### Files Likely Created or Modified

| Path                                                          | Action                    |
| ------------------------------------------------------------- | ------------------------- |
| `backend/apps/tickets/services/export.py`                   | Create                    |
| `backend/apps/tickets/api/views/`                           | Modify — export view     |
| `backend/apps/tickets/tests/api/test_export.py`             | Create                    |
| `frontend/src/features/tickets/components/ExportButton.tsx` | Create                    |
| `api-contract.md`                                           | Modify — export endpoint |

#### Expected Outcome

Authenticated users download CSV containing only their created tickets with current field values. Tickets assigned but not created by the user are excluded. Export scope cannot be bypassed.

#### Verification Steps Before Proceeding

- [ ] QA-14 and QA-15 pass
- [ ] Export excludes other users' tickets (F-09.2, F-27.1, F-27.2)
- [ ] Exported values reflect current state (S-28.1, S-28.2)
- [ ] Unauthenticated export rejected (F-26.1)

#### Validation Strategy

Execute CSV export QA scenarios; attempt scope manipulation.

#### Testing Strategy

- API tests: export scope, current values, empty export, auth required
- Test user who is assignee but not creator — ticket excluded

#### Definition of Done

- [ ] FR-26 through FR-28 and BR-09 verified
- [ ] Server-side scope enforcement tested
- [ ] `api-contract.md` updated

#### Suggested Git Commit Message

```
feat: add creator-scoped CSV export for tickets
```

---

## Phase 12: Logging & Error Handling

### Milestone M-16: Structured Logging and Centralized Error Handling

| Attribute                  | Detail                                                                                                                                                                           |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Implement structured logging, request correlation IDs, and consistent API error responses with centralized exception handling.                                                   |
| **Features Covered** | NFR-17, NFR-18, NFR-19, NFR-20, NFR-21; FR-18, FR-19 (error messaging infrastructure)                                                                                            |
| **Deliverables**     | Structured logging configuration; request ID middleware; global DRF exception handler; consistent error envelope; workflow error messages; forbidden log data guidelines applied |
| **Dependencies**     | M-09, M-10 (API layer exists to wrap)                                                                                                                                            |
| **Risks**            | Logging sensitive data; inconsistent error formats across endpoints                                                                                                              |

#### Files Likely Created or Modified

| Path                                           | Action                        |
| ---------------------------------------------- | ----------------------------- |
| `backend/config/settings/base.py`            | Modify — logging config      |
| `backend/config/middleware/request_id.py`    | Create                        |
| `backend/apps/core/api/exception_handler.py` | Create                        |
| `backend/apps/core/exceptions.py`            | Create                        |
| `backend/apps/tickets/exceptions.py`         | Modify — map to HTTP         |
| `frontend/src/api/client.ts`                 | Modify — error normalization |

#### Expected Outcome

All API errors follow a consistent envelope with `request_id`. Workflow and validation errors are user-comprehensible. Logs are structured JSON with correlation IDs. No secrets or passwords in logs.

#### Verification Steps Before Proceeding

- [ ] Validation error returns consistent format (NFR-18)
- [ ] Invalid workflow transition returns specific error code/message
- [ ] Logs include `request_id` for API requests
- [ ] Unhandled errors do not expose stack traces in production mode
- [ ] Frontend surfaces API errors to users appropriately

#### Validation Strategy

Trigger validation, workflow, and server errors; inspect response format and logs.

#### Testing Strategy

- API tests: error response structure for 400, 401, 403, 404, 409, 422
- Test workflow error message content
- Manual log inspection for structure and absence of secrets

#### Definition of Done

- [ ] Centralized exception handler in place
- [ ] Structured logging configured
- [ ] Request ID in logs and error responses
- [ ] Tests pass for error scenarios

#### Suggested Git Commit Message

```
feat: add structured logging and centralized error handling
```

---

## Phase 13: Testing

### Milestone M-17: Test Suite Completion and CI Pipeline

| Attribute                  | Detail                                                                                                                                                                                                   |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Complete automated test coverage across backend and frontend, establish CI pipeline, and record test results.                                                                                            |
| **Features Covered** | NFR-23; all FR verification;`acceptance-criteria.md` QA scenarios                                                                                                                                      |
| **Deliverables**     | Backend test suite (unit, integration, API); frontend test suite (component, hook, interaction); CI configuration; coverage report;`artifacts/test-results.md` populated; `test-strategy.md` updated |
| **Dependencies**     | M-06 through M-16 (features to test)                                                                                                                                                                     |
| **Risks**            | Insufficient workflow test coverage; flaky integration tests                                                                                                                                             |

#### Files Likely Created or Modified

| Path                                       | Action                    |
| ------------------------------------------ | ------------------------- |
| `backend/apps/tickets/tests/`            | Modify — expand coverage |
| `backend/apps/users/tests/`              | Modify                    |
| `frontend/src/**/*.test.tsx`             | Create — expand          |
| `.github/workflows/ci.yml` or equivalent | Create                    |
| `test-strategy.md`                       | Modify                    |
| `artifacts/test-results.md`              | Modify — record results  |

#### Expected Outcome

Automated tests cover all FR acceptance criteria at appropriate levels. CI runs lint, type check, and tests on every push. Coverage meets targets in `acceptance-criteria.md` (≥ 80% overall).

#### Verification Steps Before Proceeding

- [ ] All QA-01 through QA-22 scenarios pass (automated or manual with recorded results)
- [ ] Workflow matrix fully covered by tests
- [ ] CSV export scope covered by tests
- [ ] CI pipeline green
- [ ] Coverage meets minimum thresholds
- [ ] `artifacts/test-results.md` updated

#### Validation Strategy

Run full test suite; cross-reference results against `acceptance-criteria.md` final checklist.

#### Testing Strategy

- Backend: pytest, factory_boy, APIClient, `assertNumQueries` on critical paths
- Frontend: Vitest, React Testing Library, MSW
- CI: lint → type check → test → build

#### Definition of Done

- [ ] All QA scenarios executed and recorded
- [ ] CI pipeline operational
- [ ] Coverage targets met
- [ ] No blocking test failures
- [ ] `test-strategy.md` and `artifacts/test-results.md` updated

#### Suggested Git Commit Message

```
test: complete test suite and add CI pipeline
```

---

## Phase 14: Dockerization

### Milestone M-18: Docker Compose Full Stack

| Attribute                  | Detail                                                                                                                                                         |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Objective**        | Containerize backend, frontend, and database into a production-quality Docker Compose stack for local deployment.                                              |
| **Features Covered** | NFR-04, NFR-05, NFR-08                                                                                                                                         |
| **Deliverables**     | Multi-stage Dockerfiles;`docker-compose.yml`; entrypoint scripts; health checks; volume persistence; `.dockerignore`; documented Docker commands in README |
| **Dependencies**     | M-02, M-03, M-04, M-17                                                                                                                                         |
| **Risks**            | Environment variable misconfiguration in containers; data loss without named volumes                                                                           |

#### Files Likely Created or Modified

| Path                             | Action                        |
| -------------------------------- | ----------------------------- |
| `docker/backend/Dockerfile`    | Create                        |
| `docker/frontend/Dockerfile`   | Create                        |
| `docker/backend/entrypoint.sh` | Create                        |
| `docker-compose.yml`           | Modify — full stack          |
| `docker-compose.prod.yml`      | Create — optional overrides  |
| `.dockerignore`                | Create                        |
| `README.md`                    | Modify — Docker instructions |

#### Expected Outcome

`docker compose up` starts the full application stack. Data persists across container restarts. Migrations run on startup. Health checks pass. New developer can deploy from scratch using README.

#### Verification Steps Before Proceeding

- [ ] QA-19 passes — data persists after container restart
- [ ] All services reach healthy state
- [ ] Application accessible via documented URLs
- [ ] Seed data can be loaded in containerized environment
- [ ] README Docker section is accurate

#### Validation Strategy

Full stack smoke test via Docker Compose; restart containers and verify data.

#### Testing Strategy

- Smoke test: health endpoints return 200
- Integration test: create ticket in containerized environment, restart, verify persistence

#### Definition of Done

- [ ] Full stack runs via Docker Compose
- [ ] Data persists across restarts
- [ ] Health checks configured
- [ ] README updated with Docker commands
- [ ] `.dockerignore` prevents secrets and artifacts in images

#### Suggested Git Commit Message

```
build: add Docker Compose full stack with health checks
```

---

## Phase 15: Documentation & Final Review

### Milestone M-19: Documentation Completion and Acceptance Sign-Off

| Attribute                  | Detail                                                                                                                                                                                     |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Objective**        | Finalize all project documentation, execute the acceptance checklist, and obtain stakeholder sign-off.                                                                                     |
| **Features Covered** | NFR-24; all objectives O1–O7                                                                                                                                                              |
| **Deliverables**     | Complete`README.md`; finalized `api-contract.md`, `data-model.md`, `ui-flow.md`, `design-notes.md`; `artifacts/reflection.md`; acceptance checklist completed; sign-off record |
| **Dependencies**     | M-01 through M-18                                                                                                                                                                          |
| **Risks**            | Documentation drift from implemented behavior; unresolved**[PENDING]** items block sign-off                                                                                          |

#### Files Likely Created or Modified

| Path                                    | Action                                |
| --------------------------------------- | ------------------------------------- |
| `README.md`                           | Modify — complete all sections       |
| `api-contract.md`                     | Modify — finalize                    |
| `data-model.md`                       | Modify — finalize                    |
| `ui-flow.md`                          | Modify — finalize                    |
| `design-notes.md`                     | Modify — finalize                    |
| `acceptance-criteria.md`              | Modify — resolve all [PENDING] items |
| `artifacts/reflection.md`             | Modify                                |
| `artifacts/final-ai-usage-summary.md` | Modify — if applicable               |

#### Expected Outcome

All documentation is accurate and complete. Final acceptance checklist in `acceptance-criteria.md` is fully checked. Stakeholders sign off. System is ready for delivery.

#### Verification Steps Before Proceeding

- [ ] Final acceptance checklist (all sections) complete
- [ ] All **[PENDING]** items in `acceptance-criteria.md` resolved
- [ ] README enables new developer onboarding end-to-end
- [ ] No open blocking defects
- [ ] Sign-off record completed
- [ ] Out-of-scope features confirmed absent (BR-10, QA-20)

#### Validation Strategy

Walk through README setup from clean clone. Execute final acceptance checklist with Product Owner and QA.

#### Testing Strategy

Final regression pass of QA-01 through QA-22 in Dockerized environment.

#### Definition of Done

- [ ] All documentation finalized
- [ ] Final acceptance checklist 100% complete
- [ ] Stakeholder sign-off recorded
- [ ] `artifacts/reflection.md` completed
- [ ] Project objectives O1–O7 verified

#### Suggested Git Commit Message

```
docs: finalize project documentation and complete acceptance sign-off
```

---

## Cross-Cutting Concerns

Apply throughout all milestones — not deferred to a single phase.

| Concern                         | When             | Responsibility                                                                     |
| ------------------------------- | ---------------- | ---------------------------------------------------------------------------------- |
| **Incremental testing**   | Every milestone  | Write tests alongside feature code; do not batch all testing to M-17               |
| **Documentation updates** | Every milestone  | Update`api-contract.md`, `data-model.md`, `ui-flow.md` when behavior changes |
| **Code review**           | Every milestone  | PR review per`.cursor/rules/code-review.mdc` before merge                        |
| **Security**              | M-05 onward      | Server-side validation, auth on all endpoints, no secrets in code                  |
| **Performance**           | M-07, M-09, M-14 | Pagination, query optimization, no N+1                                             |
| **Conventional Commits**  | Every milestone  | One logical change per commit/PR                                                   |

---

## Requirement Traceability Matrix

| FR    | Milestone(s)           |
| ----- | ---------------------- |
| FR-01 | M-06, M-08, M-09, M-12 |
| FR-02 | M-06, M-08, M-09       |
| FR-03 | M-07, M-09, M-12       |
| FR-04 | M-07, M-09, M-12       |
| FR-05 | M-08, M-09, M-12       |
| FR-06 | M-08, M-09, M-12       |
| FR-07 | M-08, M-09, M-12       |
| FR-08 | M-14                   |
| FR-09 | M-15                   |
| FR-10 | M-08, M-10, M-13       |
| FR-11 | M-06, M-10             |
| FR-12 | M-06, M-10             |
| FR-13 | M-06, M-08, M-10       |
| FR-14 | M-07, M-10, M-13       |
| FR-15 | M-06, M-08, M-09, M-13 |
| FR-16 | M-08, M-09, M-13       |
| FR-17 | M-08, M-09, M-13       |
| FR-18 | M-08, M-09, M-16       |
| FR-19 | M-13, M-16             |
| FR-20 | M-14                   |
| FR-21 | M-14                   |
| FR-22 | M-14                   |
| FR-23 | M-14                   |
| FR-24 | M-14                   |
| FR-25 | M-14                   |
| FR-26 | M-15                   |
| FR-27 | M-15                   |
| FR-28 | M-15                   |
| FR-29 | M-09, M-12             |
| FR-30 | M-09, M-12             |

---

## Timeline Estimate

Estimates assume a single developer working incrementally. Adjust for team size and parallel workstreams.

| Milestone       | Estimated Effort       |
| --------------- | ---------------------- |
| M-01            | 0.5 day                |
| M-02            | 0.5 day                |
| M-03            | 0.5 day                |
| M-04            | 0.5 day                |
| M-05            | 1–2 days              |
| M-06            | 1–2 days              |
| M-07            | 1 day                  |
| M-08            | 2–3 days              |
| M-09            | 2–3 days              |
| M-10            | 1 day                  |
| M-11            | 1–2 days              |
| M-12            | 2–3 days              |
| M-13            | 1–2 days              |
| M-14            | 1–2 days              |
| M-15            | 1 day                  |
| M-16            | 1–2 days              |
| M-17            | 2–3 days              |
| M-18            | 1–2 days              |
| M-19            | 1 day                  |
| **Total** | **~20–30 days** |

---

## Risk Register (Project-Level)

| ID    | Risk                                         | Mitigation                                                         |
| ----- | -------------------------------------------- | ------------------------------------------------------------------ |
| RP-01 | Unresolved open questions cause rework       | Enforce resolution schedule above; block milestones until resolved |
| RP-02 | Scope creep (user management, notifications) | Reference out-of-scope list in every PR review                     |
| RP-03 | Workflow logic in wrong layer                | Enforce service layer in M-08; code review gate                    |
| RP-04 | CSV export scope bypass                      | Dedicated security tests in M-15                                   |
| RP-05 | Insufficient test coverage                   | Incremental testing; M-17 coverage gate                            |
| RP-06 | Docker issues discovered late                | Early DB container in M-04; full stack in M-18                     |
| RP-07 | Documentation drift                          | Update docs in same milestone as feature                           |

---

## Global Definition of Done (Project)

The project is complete when:

- [ ] All milestones M-01 through M-19 are complete
- [ ] All FR-01 through FR-30 acceptance criteria verified
- [ ] All BR-01 through BR-11 business rules verified
- [ ] All QA-01 through QA-22 scenarios pass
- [ ] Final acceptance checklist in `acceptance-criteria.md` is 100% complete
- [ ] Stakeholder sign-off recorded
- [ ] Application deployable locally via Docker Compose using README instructions
- [ ] No open blocking defects

---

## Revision History

| Version | Date       | Author           | Changes                                                        |
| ------- | ---------- | ---------------- | -------------------------------------------------------------- |
| 1.0     | 2026-07-20 | Development Team | Initial implementation plan derived from approved requirements |

---

*Document status: Approved for execution. Begin with M-01.*
