# Design Notes

## Purpose

This document defines the technical design of the internal **Support Ticket Management System** before implementation begins. It translates approved requirements (`requirements-analysis.md`), acceptance criteria (`acceptance-criteria.md`), and the execution roadmap (`implementation-plan.md`) into architecture, patterns, and design decisions.

**Audience:** Developers, reviewers, QA, and technical leads.

**Scope:** Architecture and design only — no implementation code. Detailed endpoint contracts belong in `api-contract.md`; entity details belong in `data-model.md`.

---

## Architecture Overview

The system is a **three-tier web application** consisting of a React single-page application (SPA), a Django REST Framework (DRF) API, and a PostgreSQL database. All components run locally via Docker Compose and communicate over HTTP.

### Design Goals

| Goal | How Achieved |
|------|--------------|
| **Maintainability** | Layered backend (API → Service → Selector → Model); feature-based frontend |
| **Testability** | Business logic isolated in services; selectors and services unit-testable without HTTP |
| **Security** | Server-side validation and authorization; JWT authentication; creator-scoped export enforced in services |
| **Consistency** | Centralized error handling; structured logging; uniform API response envelope |
| **Incremental delivery** | Milestone-based implementation (M-01–M-19) with vertical slices per feature |

### Architectural Style

- **Backend:** Layered (Clean) Architecture with Service Layer pattern
- **Frontend:** Feature-based component architecture with presentation/container separation
- **API:** RESTful, resource-oriented, versioned (`/api/v1/`)
- **Data:** Relational model in PostgreSQL with Django ORM and migrations

### Resolved Design Decisions (Former Open Questions)

The following decisions close open questions from `requirements-analysis.md` for implementation:

| ID | Decision |
|----|----------|
| DD-01 | **Authentication:** JWT via `djangorestframework-simplejwt` (access + refresh tokens) |
| DD-02 | **Authorization:** Flat permission model — any authenticated user may view, create, edit, assign, comment, and transition tickets (A-04) |
| DD-03 | **Ticket visibility:** All authenticated users see all tickets in list and detail |
| DD-04 | **Priority values:** `Low`, `Medium`, `High`, `Critical`; default on create: `Medium` |
| DD-05 | **Unassigned tickets:** Permitted; `assigned_user` is nullable |
| DD-06 | **Terminal states:** `Closed` and `Cancelled` tickets are read-only for field edits; status cannot change |
| DD-07 | **Comments on terminal tickets:** Permitted (preserves collaboration audit trail) |
| DD-08 | **Title search:** Case-insensitive partial match (`icontains`) |
| DD-09 | **Filters:** Combinable with logical AND |
| DD-10 | **Pagination:** Default page size 25; maximum 100; page-number based |
| DD-11 | **Field limits:** Title 200 chars; description 5000 chars; comment 2000 chars |
| DD-12 | **CSV export:** Headers always present; zero rows when user has no created tickets |
| DD-13 | **Timestamps:** Stored in UTC; displayed in user's locale or UTC consistently |
| DD-14 | **Concurrent edits:** Last-write-wins; no optimistic locking in v1 |

---

## Technology Stack

| Layer | Technology | Version Policy |
|-------|------------|----------------|
| Language (backend) | Python | 3.14 |
| Web framework | Django | 5.x (latest stable) |
| API framework | Django REST Framework | Latest stable |
| Authentication | djangorestframework-simplejwt | Latest stable |
| Filtering | django-filter | Latest stable |
| API schema | drf-spectacular | Latest stable |
| Logging | structlog | Latest stable |
| Environment config | django-environ | Latest stable |
| Database | PostgreSQL | 17.x |
| Language (frontend) | TypeScript | Latest stable |
| UI library | React | 19.x |
| Build tool | Vite | Latest stable |
| Routing | React Router | v7+ |
| HTTP client | Axios | Latest stable |
| Server state | TanStack Query (React Query) | Latest stable |
| Forms | React Hook Form + Zod | Latest stable |
| Containerization | Docker + Docker Compose | Latest stable |
| App server (prod) | Gunicorn | Latest stable |
| Static serving (prod) | Nginx | Latest stable |

---

## High-Level System Architecture

```mermaid
flowchart TB
    subgraph Client["Client Tier"]
        Browser["Browser\n(React 19 SPA)"]
    end

    subgraph App["Application Tier"]
        Nginx["Nginx\n(static + reverse proxy)"]
        Django["Django + DRF\n(API Server)"]
    end

    subgraph Data["Data Tier"]
        PG["PostgreSQL"]
    end

    Browser -->|HTTPS / HTTP| Nginx
    Nginx -->|/api/*| Django
    Nginx -->|/* static| Browser
    Django -->|SQL| PG
```

### Runtime Topology (Docker Compose)

```mermaid
flowchart LR
    subgraph compose["docker-compose"]
        FE["frontend\n(Vite dev / Nginx prod)"]
        BE["backend\n(Gunicorn / runserver)"]
        DB["db\n(PostgreSQL)"]
    end

    FE -->|VITE_API_URL| BE
    BE --> DB
```

| Service | Development | Production |
|---------|-------------|------------|
| Frontend | Vite dev server on port 5173 | Nginx serving built assets |
| Backend | Django `runserver` on port 8000 | Gunicorn on port 8000 |
| Database | PostgreSQL with named volume | PostgreSQL with named volume |

### Communication

- Frontend communicates with backend exclusively via REST API over HTTP.
- No direct database access from the frontend.
- No message queue or async worker in v1 scope (synchronous request/response only).

---

## Backend Architecture

### Layered Architecture

```mermaid
flowchart TD
    subgraph api["API Layer"]
        Views["ViewSets / APIViews"]
        Serializers["Serializers"]
        Permissions["Permissions"]
        Filters["FilterSets"]
    end

    subgraph domain["Domain Layer"]
        Services["Services\n(write logic)"]
        Selectors["Selectors\n(read logic)"]
    end

    subgraph data["Data Layer"]
        Models["Django Models"]
        ORM["Django ORM"]
    end

    Views --> Serializers
    Views --> Permissions
    Views --> Services
    Views --> Selectors
    Serializers --> Services
    Services --> Models
    Selectors --> Models
    Models --> ORM
```

### Layer Responsibilities

| Layer | Responsibility | Must Not |
|-------|----------------|----------|
| **API (views)** | HTTP routing, auth, permissions, pagination, call services/selectors, map exceptions to responses | Contain business rules or ORM query logic |
| **Serializers** | Input validation, type coercion, output shaping, delegate `create()`/`update()` to services | Send emails, enforce workflow, complex domain rules |
| **Services** | Business logic, workflow transitions, transactions, CSV export, comment creation | Return HTTP responses |
| **Selectors** | Read-only queries, filtering, `select_related`/`prefetch_related` | Call `.save()`, `.delete()`, or mutate state |
| **Models** | Schema, constraints, enums, simple properties | Orchestrate workflows or external calls |

### Django Apps

| App | Responsibility |
|-----|----------------|
| `apps.users` | Custom user model (pre-seeded), authentication endpoints, user listing for assignment dropdowns |
| `apps.tickets` | Ticket and Comment models, services, selectors, API |
| `apps.core` | Shared exceptions, exception handler, pagination, base permissions, middleware |

### Key Backend Patterns

- **Service functions** with keyword-only arguments: `create_ticket(*, title, description, created_by, ...)`
- **Domain exceptions** in each app (e.g., `InvalidStatusTransitionError`, `TicketNotEditableError`)
- **Global exception handler** maps domain exceptions to HTTP status codes and error envelope
- **Custom `FilterSet`** classes for ticket list filtering
- **`@transaction.atomic`** on multi-step service operations

### Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant FE as React SPA
    participant API as DRF API
    participant DB as PostgreSQL

    U->>FE: Enter credentials
    FE->>API: POST /api/v1/auth/login/
    API->>DB: Validate user
    DB-->>API: User record
    API-->>FE: access + refresh tokens
    FE->>FE: Store tokens (memory / secure storage)
    FE->>API: GET /api/v1/tickets/ (Authorization: Bearer)
    API->>API: Validate JWT
    API->>DB: Query tickets
    DB-->>API: Results
    API-->>FE: Paginated JSON
```

| Token | TTL | Purpose |
|-------|-----|---------|
| Access token | 15 minutes | API authorization header |
| Refresh token | 7 days | Obtain new access token without re-login |

---

## Frontend Architecture

### Structural Overview

```mermaid
flowchart TD
    subgraph pages["Pages (thin)"]
        LoginPage
        TicketListPage
        TicketDetailPage
        CreateTicketPage
    end

    subgraph features["Features"]
        AuthFeature["features/auth"]
        TicketsFeature["features/tickets"]
    end

    subgraph shared["Shared"]
        Components["components/ui"]
        API["api/client"]
        Layouts["layouts"]
        Routes["routes"]
    end

    pages --> features
    features --> shared
    TicketsFeature --> API
    AuthFeature --> API
```

### Layer Responsibilities

| Layer | Responsibility |
|-------|----------------|
| **Pages** | Route entry points; compose feature components |
| **Features** | Domain-specific components, hooks, API modules, types, schemas |
| **components/ui** | Reusable presentation primitives (Button, Input, Modal, Badge) |
| **api/client** | Axios instance, interceptors, auth header, error normalization |
| **layouts** | App shell, navigation, auth layout |
| **routes** | Router config, lazy loading, auth guards |

### State Management Strategy

| State Type | Approach |
|------------|----------|
| Auth session | React Context + `useAuth` hook; tokens in memory with refresh logic |
| Server data (tickets, comments) | TanStack Query — caching, refetch, invalidation |
| UI state (forms, modals) | Local `useState` / React Hook Form |
| Filter/search params | URL search params (shareable, bookmarkable) |

### Frontend Design Rules

- **No data fetching in `components/ui/`** — hooks and feature components own async logic.
- **API calls only through `features/*/api/` or shared `api/client`**.
- **Workflow UI** derives allowed next statuses from a shared transition map mirroring the backend state machine; backend remains authoritative.
- **Error display** via toast or inline alert from normalized `ApiError` type.

---

## Database Design Approach

### Design Principles

| Principle | Application |
|-----------|-------------|
| UUID primary keys | All externally exposed entities (User, Ticket, Comment) |
| Timestamps | `created_at`, `updated_at` on Ticket; `created_at` on Comment |
| Enumerated types | `TextChoices` for `TicketStatus` and `TicketPriority` |
| Referential integrity | Foreign keys with explicit `on_delete` behavior |
| Indexing | Index all filter columns: `status`, `priority`, `created_by_id`, `assigned_user_id`, `created_at` |
| Migrations | Forward-only Django migrations; one logical change per file |
| Seed data | Management command for users and sample tickets in all workflow states |

### Conceptual Entity Model

```mermaid
erDiagram
    USER ||--o{ TICKET : creates
    USER ||--o{ TICKET : "assigned to"
    USER ||--o{ COMMENT : authors
    TICKET ||--o{ COMMENT : has

    USER {
        uuid id PK
        string email UK
        string first_name
        string last_name
        string password_hash
        boolean is_active
        datetime created_at
    }

    TICKET {
        uuid id PK
        string title
        text description
        enum priority
        enum status
        uuid assigned_user_id FK
        uuid created_by_id FK
        datetime created_at
        datetime updated_at
    }

    COMMENT {
        uuid id PK
        uuid ticket_id FK
        text message
        uuid created_by_id FK
        datetime created_at
    }
```

### Entity Summary

| Entity | Description | Key Constraints |
|--------|-------------|-----------------|
| **User** | Pre-seeded internal employee; Django `AUTH_USER_MODEL` | Unique email; no user management API |
| **Ticket** | Support request with workflow state | Title and description required; status defaults to `Open` |
| **Comment** | Message on a ticket | Must reference existing ticket; message required |

### `on_delete` Behavior

| Relationship | Policy | Rationale |
|--------------|--------|-----------|
| Ticket → Created By (User) | `PROTECT` | Preserve audit trail; users are never deleted in scope |
| Ticket → Assigned User (User) | `SET_NULL` | Assignment can be cleared; user record protected |
| Comment → Ticket | `CASCADE` | Comments cannot exist without ticket (BR-07) |
| Comment → Created By (User) | `PROTECT` | Preserve authorship |

### Indexing Strategy

| Table | Indexed Columns | Reason |
|-------|-----------------|--------|
| Ticket | `status`, `priority`, `created_by_id`, `assigned_user_id`, `created_at` | Filter and sort in list API |
| Ticket | `title` (GIN trigram or `icontains` via btree) | Title search — evaluate trigram if performance requires |
| Comment | `ticket_id`, `created_at` | Detail view comment loading |

Full column definitions and constraints are documented in `data-model.md`.

---

## Application Folder Structure

```
/
├── backend/
│   ├── config/
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   ├── production.py
│   │   │   └── test.py
│   │   ├── middleware/
│   │   │   └── request_id.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── apps/
│   │   ├── core/
│   │   │   ├── api/
│   │   │   │   ├── exception_handler.py
│   │   │   │   └── pagination.py
│   │   │   └── exceptions.py
│   │   ├── users/
│   │   │   ├── models/
│   │   │   ├── api/
│   │   │   ├── management/commands/seed_data.py
│   │   │   └── tests/
│   │   └── tickets/
│   │       ├── models/
│   │       │   ├── ticket.py
│   │       │   └── comment.py
│   │       ├── selectors/
│   │       │   └── ticket.py
│   │       ├── services/
│   │       │   ├── ticket.py
│   │       │   ├── workflow.py
│   │       │   ├── comment.py
│   │       │   └── export.py
│   │       ├── api/
│   │       │   ├── serializers/
│   │       │   ├── views/
│   │       │   ├── filters.py
│   │       │   ├── permissions.py
│   │       │   └── urls.py
│   │       ├── exceptions.py
│   │       ├── migrations/
│   │       └── tests/
│   ├── manage.py
│   └── requirements/
│       ├── base.txt
│       ├── dev.txt
│       └── prod.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── client.ts
│   │   ├── components/ui/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   │   ├── components/
│   │   │   │   ├── hooks/
│   │   │   │   └── api/
│   │   │   └── tickets/
│   │   │       ├── components/
│   │   │       ├── hooks/
│   │   │       ├── api/
│   │   │       ├── schemas/
│   │   │       └── types/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── types/
│   │   └── utils/
│   ├── package.json
│   └── vite.config.ts
├── docker/
│   ├── backend/
│   │   ├── Dockerfile
│   │   └── entrypoint.sh
│   └── frontend/
│       └── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## Component Responsibilities

### Backend Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `TicketViewSet` | `tickets/api/views/` | CRUD, list with pagination, delegate to services/selectors |
| `CommentViewSet` | `tickets/api/views/` | Nested create/list on tickets |
| `TicketExportView` | `tickets/api/views/` | CSV download; calls export service |
| `TicketCreateSerializer` | `tickets/api/serializers/` | Validate create input; call `create_ticket` service |
| `TicketUpdateSerializer` | `tickets/api/serializers/` | Validate update input; call `update_ticket` service |
| `TicketFilterSet` | `tickets/api/filters.py` | Map query params to selector filters |
| `create_ticket` | `tickets/services/ticket.py` | Create ticket with defaults (Open, Medium priority) |
| `update_ticket` | `tickets/services/ticket.py` | Update fields; enforce terminal-state read-only |
| `transition_ticket_status` | `tickets/services/workflow.py` | Validate and apply status transitions |
| `assign_ticket` | `tickets/services/ticket.py` | Validate user exists; set assigned_user |
| `create_comment` | `tickets/services/comment.py` | Validate ticket exists; create comment |
| `export_user_tickets_csv` | `tickets/services/export.py` | Filter by creator; generate CSV |
| `get_tickets_list` | `tickets/selectors/ticket.py` | Paginated, filtered queryset with optimizations |
| `get_ticket_detail` | `tickets/selectors/ticket.py` | Single ticket with prefetched comments |
| `InvalidStatusTransitionError` | `tickets/exceptions.py` | Raised on disallowed workflow transition |
| `TicketNotEditableError` | `tickets/exceptions.py` | Raised on edit of Closed/Cancelled ticket |

### Frontend Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `LoginForm` | `features/auth/components/` | Credential input; call login API |
| `AuthProvider` | `features/auth/` | Hold auth state; provide `useAuth` |
| `ProtectedRoute` | `routes/` | Redirect unauthenticated users to login |
| `AppLayout` | `layouts/` | Navigation shell, logout, outlet |
| `TicketList` | `features/tickets/components/` | Render paginated table; link to detail |
| `TicketFilters` | `features/tickets/components/` | Search and filter controls bound to URL params |
| `TicketForm` | `features/tickets/components/` | Create/edit title, description, priority |
| `AssigneeSelect` | `features/tickets/components/` | User dropdown for assignment |
| `StatusTransition` | `features/tickets/components/` | Show allowed transitions; handle errors |
| `CommentList` | `features/tickets/components/` | Display comments chronologically |
| `AddCommentForm` | `features/tickets/components/` | Submit new comment |
| `ExportButton` | `features/tickets/components/` | Trigger CSV download |
| `useTickets` | `features/tickets/hooks/` | TanStack Query hook for ticket list |
| `useTicket` | `features/tickets/hooks/` | TanStack Query hook for ticket detail |

---

## Data Flow

### Create Ticket

```mermaid
sequenceDiagram
    participant U as User
    participant FE as TicketForm
    participant API as TicketViewSet
    participant S as create_ticket service
    participant DB as PostgreSQL

    U->>FE: Submit form
    FE->>API: POST /api/v1/tickets/
    API->>API: Serializer validates input
    API->>S: create_ticket(title, description, created_by)
    S->>DB: INSERT ticket (status=Open, priority=Medium)
    DB-->>S: Ticket record
    S-->>API: Ticket
    API-->>FE: 201 Created + JSON
    FE->>FE: Invalidate ticket list cache
    FE-->>U: Redirect to detail
```

### Status Transition

```mermaid
sequenceDiagram
    participant U as User
    participant FE as StatusTransition
    participant API as TicketViewSet
    participant W as transition_ticket_status
    participant DB as PostgreSQL

    U->>FE: Select new status
    FE->>API: PATCH /api/v1/tickets/{id}/ (status)
    API->>W: transition_ticket_status(ticket, new_status)
    alt Valid transition
        W->>DB: UPDATE status, updated_at
        DB-->>W: OK
        W-->>API: Updated ticket
        API-->>FE: 200 OK
    else Invalid transition
        W-->>API: InvalidStatusTransitionError
        API-->>FE: 422 + error envelope
        FE-->>U: Display validation message
    end
```

### CSV Export

```mermaid
sequenceDiagram
    participant U as User
    participant FE as ExportButton
    participant API as TicketExportView
    participant E as export_user_tickets_csv
    participant DB as PostgreSQL

    U->>FE: Click Export
    FE->>API: GET /api/v1/tickets/export/
    API->>E: export_user_tickets_csv(user=request.user)
    E->>DB: SELECT tickets WHERE created_by = user
    DB-->>E: Ticket rows
    E-->>API: CSV content
    API-->>FE: 200 text/csv
    FE-->>U: File download
```

### Read Ticket List with Filters

```mermaid
flowchart LR
    A["URL params\n?status=Open&priority=High"] --> B["TicketFilters UI"]
    B --> C["useTickets hook"]
    C --> D["GET /api/v1/tickets/"]
    D --> E["TicketFilterSet"]
    E --> F["get_tickets_list selector"]
    F --> G["PostgreSQL"]
    G --> F
    F --> E
    E --> D
    D --> C
    C --> B
    B --> H["TicketList render"]
```

---

## API Design Principles

### Conventions

| Aspect | Convention |
|--------|------------|
| Base URL | `/api/v1/` |
| Resources | Plural nouns, kebab-case: `/tickets/`, `/users/` |
| Nesting | One level: `/tickets/{id}/comments/` |
| Actions | POST for non-CRUD: `/tickets/{id}/transition/` (optional; PATCH status also acceptable) |
| Auth header | `Authorization: Bearer <access_token>` |
| Content type | `application/json`; CSV export: `text/csv` |
| Pagination | `?page=1&page_size=25` |
| Filtering | `?status=Open&priority=High&assigned_user={uuid}&created_by={uuid}&search=keyword` |
| Sorting | `?ordering=-created_at` (default: newest first) |

### Response Envelope

**Success (single resource):** Direct resource JSON body.

**Success (collection):**

```json
{
  "count": 142,
  "next": "/api/v1/tickets/?page=2",
  "previous": null,
  "results": []
}
```

**Error:**

```json
{
  "error": {
    "code": "INVALID_STATUS_TRANSITION",
    "message": "Cannot transition from Open to Resolved.",
    "details": [
      { "field": "status", "message": "Allowed transitions from Open: In Progress, Cancelled." }
    ],
    "request_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

### HTTP Status Code Mapping

| Status | When |
|--------|------|
| 200 | Successful GET, PATCH, PUT |
| 201 | Successful POST (create) |
| 204 | Successful DELETE (if applicable) |
| 400 | Malformed request |
| 401 | Missing or invalid authentication |
| 403 | Authenticated but not permitted |
| 404 | Resource not found |
| 409 | Conflict (duplicate) |
| 422 | Domain rule violation (invalid transition, not editable) |
| 429 | Rate limited |
| 500 | Unhandled server error |

### Endpoint Summary

Full request/response schemas are defined in `api-contract.md`.

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/auth/login/` | Obtain JWT tokens |
| POST | `/api/v1/auth/refresh/` | Refresh access token |
| GET | `/api/v1/users/` | List users (for assignment dropdown) |
| GET | `/api/v1/tickets/` | Paginated, filterable ticket list |
| POST | `/api/v1/tickets/` | Create ticket |
| GET | `/api/v1/tickets/{id}/` | Ticket detail with comments |
| PATCH | `/api/v1/tickets/{id}/` | Update ticket fields / status |
| GET | `/api/v1/tickets/export/` | CSV export (creator-scoped) |
| GET | `/api/v1/tickets/{id}/comments/` | List comments |
| POST | `/api/v1/tickets/{id}/comments/` | Add comment |
| GET | `/api/v1/health/` | Liveness check |
| GET | `/api/v1/health/ready/` | Readiness (includes DB check) |

---

## Validation Strategy

### Validation Layers

```mermaid
flowchart TD
    A["User Input"] --> B["Frontend\n(Zod + React Hook Form)"]
    B --> C["API Serializer\n(DRF field validation)"]
    C --> D["Service Layer\n(domain rules)"]
    D --> E["Database\n(constraints)"]
```

| Layer | Validates | Example |
|-------|-----------|---------|
| **Frontend** | Format, required fields, length | Title not empty before submit |
| **Serializer** | Types, lengths, allowed enum values | Priority must be valid choice |
| **Service** | Business rules, workflow, editability | Cannot edit Closed ticket; invalid transition |
| **Database** | NOT NULL, FK integrity, CHECK | Comment requires ticket_id |

### Field Validation Rules

| Field | Rules |
|-------|-------|
| Title | Required; 1–200 characters; trimmed |
| Description | Required; 1–5000 characters; trimmed |
| Priority | Required; one of: `Low`, `Medium`, `High`, `Critical` |
| Status | Valid enum; transitions enforced in service |
| Assigned User | Optional; must reference existing active user |
| Comment message | Required; 1–2000 characters; trimmed |

### Workflow Validation

- Transition validation occurs exclusively in `transition_ticket_status` service (BR-05, BR-06).
- Serializers may accept a `status` field on update but delegate transition logic to the workflow service.
- Frontend mirrors allowed transitions for UX but never relies on client-side enforcement alone.

---

## Error Handling Strategy

### Backend

```mermaid
flowchart TD
    A["Exception raised"] --> B{"Type?"}
    B -->|ValidationError| C["400 VALIDATION_ERROR"]
    B -->|InvalidStatusTransitionError| D["422 INVALID_STATUS_TRANSITION"]
    B -->|TicketNotEditableError| E["422 TICKET_NOT_EDITABLE"]
    B -->|NotFound| F["404 NOT_FOUND"]
    B -->|PermissionDenied| G["403 PERMISSION_DENIED"]
    B -->|Unhandled| H["500 INTERNAL_ERROR\n+log with exc_info"]
    C --> I["exception_handler\nconsistent envelope"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

| Principle | Implementation |
|-----------|----------------|
| Single handler | DRF `EXCEPTION_HANDLER` setting pointing to `core.api.exception_handler` |
| Domain exceptions | Raised in services; never catch-and-ignore |
| User-facing messages | Clear, non-technical; no stack traces in production |
| Request ID | Included in every error response and log entry |
| Workflow errors | Specific code `INVALID_STATUS_TRANSITION` with allowed transitions in `details` |

### Frontend

- Axios response interceptor normalizes errors to `ApiError` type.
- Forms display field-level errors from `details` array.
- Global toast or alert for non-field errors (401 → redirect to login).
- Error boundary catches render failures; does not catch API errors.

---

## Logging Strategy

### Configuration

| Environment | Format | Level |
|-------------|--------|-------|
| Development | Console (colored, human-readable) | DEBUG |
| Production | JSON (structlog) | INFO |
| Test | Disabled or WARNING | WARNING |

### Structured Log Fields

| Field | Source |
|-------|--------|
| `event` | Operation name (e.g., `ticket_created`, `status_transition_rejected`) |
| `request_id` | Request ID middleware |
| `user_id` | Authenticated user |
| `ticket_id` | When applicable |
| `timestamp` | Auto |
| `level` | DEBUG / INFO / WARNING / ERROR |

### What to Log

| Event | Level |
|-------|-------|
| Ticket created, status changed, comment added | INFO |
| Invalid transition attempted | WARNING |
| Authentication failure | WARNING |
| Unhandled exception | ERROR with `exc_info` |
| CSV export initiated | INFO (user_id, row count) |

### What Never to Log

- Passwords, JWT tokens, refresh tokens
- Full request bodies with PII
- Stack traces in API responses (logs only)

---

## State Machine Design

### States

| State | Description | Terminal |
|-------|-------------|----------|
| `Open` | Newly created; awaiting work | No |
| `In Progress` | Actively being worked | No |
| `Resolved` | Work complete; pending closure | No |
| `Closed` | Fully completed | **Yes** |
| `Cancelled` | Withdrawn / abandoned | **Yes** |

### Transition Table

```mermaid
stateDiagram-v2
    [*] --> Open : create ticket

    Open --> InProgress : start work
    Open --> Cancelled : cancel

    InProgress --> Resolved : resolve
    InProgress --> Cancelled : cancel

    Resolved --> Closed : close

    Closed --> [*]
    Cancelled --> [*]
```

| From | To | Allowed |
|------|----|---------|
| Open | In Progress | Yes |
| Open | Cancelled | Yes |
| Open | Resolved | **No** |
| Open | Closed | **No** |
| In Progress | Resolved | Yes |
| In Progress | Cancelled | Yes |
| In Progress | Open | **No** |
| Resolved | Closed | Yes |
| Resolved | Open | **No** |
| Resolved | In Progress | **No** |
| Closed | *any* | **No** |
| Cancelled | *any* | **No** |

### State Behavior Rules

| State | Field Edits | Status Change | Comments |
|-------|-------------|---------------|----------|
| Open | Allowed | Allowed (per matrix) | Allowed |
| In Progress | Allowed | Allowed (per matrix) | Allowed |
| Resolved | Allowed | Allowed → Closed only | Allowed |
| Closed | **Not allowed** | **Not allowed** | Allowed |
| Cancelled | **Not allowed** | **Not allowed** | Allowed |

### Implementation Location

- Transition rules live in `tickets/services/workflow.py` as a constant map: `ALLOWED_TRANSITIONS: dict[TicketStatus, set[TicketStatus]]`.
- `transition_ticket_status(*, ticket, new_status, actor)` validates against the map and raises `InvalidStatusTransitionError` on violation.
- Unit tests parametrize all allowed and denied transitions (FR-16, FR-17).

---

## Security Considerations

| Area | Design Decision |
|------|-----------------|
| **Authentication** | JWT; all API endpoints require authentication except `/health/` and `/auth/login/` |
| **Authorization** | `IsAuthenticated` default; flat model — all authenticated users have equal access (DD-02) |
| **CSV export scope** | Enforced in `export_user_tickets_csv` service by filtering `created_by=request.user` — never trust client parameters (BR-09, S-04) |
| **Input validation** | Server-side on every endpoint (NFR-17) |
| **SQL injection** | Django ORM only; parameterized queries for any raw SQL |
| **XSS** | React auto-escapes; no `dangerouslySetInnerHTML` |
| **CORS** | Explicit allowed origins from environment variable |
| **CSRF** | Not required for JWT-only API; enabled if session auth added later |
| **Secrets** | Environment variables only; never in source or Docker image layers |
| **Error leakage** | No stack traces or SQL in production responses (S-08) |
| **Rate limiting** | DRF throttling on login and export endpoints |
| **Password storage** | Django `PBKDF2` hasher (default); seed users use strong test passwords locally |

---

## Scalability & Maintainability Considerations

### Scalability (Current Scope)

| Concern | v1 Approach | Future Option |
|---------|-------------|---------------|
| Ticket volume | Pagination + DB indexes | Cursor pagination; read replicas |
| Search | `icontains` on title with index | PostgreSQL full-text search (FE-12) |
| CSV export | Synchronous streaming response | Async export job with Celery (FE-11) |
| Concurrent writes | Last-write-wins (DD-14) | Optimistic locking with `version` field |
| Horizontal scaling | Stateless API behind load balancer | Session-less JWT supports scaling |

### Maintainability

| Practice | Benefit |
|----------|---------|
| Layered architecture | Change business rules without touching API or UI |
| Typed Python (3.14) + TypeScript | Catch errors at development time |
| OpenAPI schema via drf-spectacular | Contract documentation auto-generated |
| Conventional Commits | Readable history; automated changelog potential |
| Cursor rules (`.cursor/rules/`) | Consistent AI and human developer behavior |
| Milestone-based delivery | Each increment is testable and deployable |
| Domain exceptions | Explicit error contracts between layers |

### Testing Strategy (Design-Level)

| Layer | Test Type |
|-------|-----------|
| Models | Unit — constraints, defaults, choices |
| Services | Unit — workflow matrix, business rules, export scope |
| Selectors | Unit — query correctness, `assertNumQueries` |
| API | Integration — auth, CRUD, workflow rejection, export |
| Frontend | Component, hook, interaction tests with MSW |

---

## Design Decisions & Trade-offs

### DD-T-01: JWT vs Session Authentication

| Option | Pros | Cons |
|--------|------|------|
| **JWT (chosen)** | Stateless API; SPA-friendly; scales horizontally | Token revocation requires extra mechanism |
| Session | Easy revocation; Django built-in | CSRF complexity for SPA; sticky sessions |

**Decision:** JWT with short-lived access tokens and refresh endpoint. User management is out of scope; token blacklist is not needed in v1.

---

### DD-T-02: Flat vs Role-Based Permissions

| Option | Pros | Cons |
|--------|------|------|
| **Flat (chosen)** | Matches current requirements; simpler v1 | May be too permissive for some orgs |
| RBAC | Fine-grained control | Out of scope; adds complexity |

**Decision:** `IsAuthenticated` on all endpoints. RBAC deferred to future enhancement (FE-03).

---

### DD-T-03: All Tickets Visible vs Scoped Visibility

| Option | Pros | Cons |
|--------|------|------|
| **All tickets (chosen)** | Supports internal support team visibility | Less privacy between departments |
| Creator + assignee only | More private | Harder for support leads to discover tickets |

**Decision:** All authenticated users see all tickets (DD-03). Aligns with internal support tool where transparency aids resolution.

---

### DD-T-04: Terminal State Editability

| Option | Pros | Cons |
|--------|------|------|
| **Read-only fields (chosen)** | Preserves record integrity | Users cannot fix typos on closed tickets |
| Allow edits on Closed | Flexible | Audit confusion; workflow ambiguity |

**Decision:** Closed and Cancelled tickets reject field edits (DD-06). Comments still allowed for post-resolution notes.

---

### DD-T-05: Status Transition via PATCH vs Dedicated Endpoint

| Option | Pros | Cons |
|--------|------|------|
| **PATCH with status field (chosen)** | RESTful; fewer endpoints | Mixed with general update logic |
| POST `/transition/` | Explicit intent | Extra endpoint to maintain |

**Decision:** PATCH on ticket resource; service layer separates `transition_ticket_status` from general `update_ticket` internally.

---

### DD-T-06: Synchronous vs Async CSV Export

| Option | Pros | Cons |
|--------|------|------|
| **Synchronous (chosen)** | Simple; no job infrastructure | May timeout on very large exports |
| Async (Celery) | Handles large datasets | Out of scope; adds infrastructure |

**Decision:** Synchronous streaming CSV. Acceptable for internal use with per-user creator scope limiting volume.

---

### DD-T-07: Soft Delete vs Hard Delete

| Option | Pros | Cons |
|--------|------|------|
| No delete in v1 (chosen) | Simplest; tickets use workflow Cancelled | No way to remove erroneous tickets |
| Soft delete | Recoverable | Extra complexity; filter on all queries |

**Decision:** No ticket delete endpoint in v1. `Cancelled` status serves as the withdrawal mechanism.

---

### DD-T-08: Last-Write-Wins vs Optimistic Locking

| Option | Pros | Cons |
|--------|------|------|
| **Last-write-wins (chosen)** | Simple; no version field | Concurrent edits may silently overwrite |
| Optimistic locking | Detects conflicts | Extra UI and API complexity |

**Decision:** Last-write-wins for v1 (DD-14). Document in user-facing docs; revisit if concurrent edit issues arise (OQ-17).

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| `requirements-analysis.md` | Source requirements |
| `acceptance-criteria.md` | Testable criteria derived from this design |
| `implementation-plan.md` | Milestone sequence for building this design |
| `api-contract.md` | Detailed endpoint schemas (to be completed in M-09) |
| `data-model.md` | Detailed entity definitions (to be completed in M-06) |
| `ui-flow.md` | User flow diagrams (to be completed in M-13) |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-07-20 | Development Team | Initial technical design; resolved open questions DD-01–DD-14 |

---

*Document status: Approved for implementation. Begin with M-01 per `implementation-plan.md`.*
