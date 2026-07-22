# Data Model

## Purpose

This document defines the complete **logical database design** for the internal Support Ticket Management System. It describes entities, relationships, constraints, indexes, and data integrity rules used by PostgreSQL.

**Audience:** Developers, database administrators, QA, and reviewers.

**Scope:** Logical data model only — no Django model code and no SQL DDL.

**Reference documents:** `requirements-analysis.md`, `acceptance-criteria.md`, `implementation-plan.md`, `design-notes.md`

---

## Database Overview

| Attribute                      | Value                                                             |
| ------------------------------ | ----------------------------------------------------------------- |
| **Database engine**      | PostgreSQL 17.x                                                   |
| **Character set**        | UTF-8                                                             |
| **Timezone**             | UTC (`TIMESTAMPTZ` for all datetime columns)                    |
| **Primary key strategy** | UUID v4 for all entities                                          |
| **ORM**                  | Django ORM (implementation detail; migrations managed via Django) |
| **Scope**                | Three core entities:`users`, `tickets`, `comments`          |
| **User management**      | Users are pre-seeded; no user lifecycle tables in scope           |
| **Soft delete**          | Not used in v1;`Cancelled` ticket status serves as withdrawal   |
| **Multi-tenancy**        | Not supported; single internal organization                       |

### Design Principles

1. **Referential integrity** — All relationships enforced via foreign keys with explicit delete behavior.
2. **Immutability of audit fields** — `created_by` and `created_at` are set at insert and never updated.
3. **Enumerated domains** — Status and priority stored as controlled enum values, not free text.
4. **Index for access patterns** — Columns used in filters, sorts, and joins are indexed.
5. **No orphan comments** — Every comment must reference an existing ticket.
6. **Creator-scoped export** — `tickets.created_by_id` is the authoritative field for CSV export scope (BR-09).

---

## Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ TICKETS : "creates (created_by)"
    USERS ||--o{ TICKETS : "assigned to (assigned_user)"
    USERS ||--o{ COMMENTS : "authors (created_by)"
    TICKETS ||--o{ COMMENTS : "has"

    USERS {
        uuid id PK
        varchar email UK
        varchar first_name
        varchar last_name
        varchar password
        boolean is_active
        boolean is_staff
        timestamptz created_at
        timestamptz updated_at
    }

    TICKETS {
        uuid id PK
        varchar title
        text description
        ticket_priority priority
        ticket_status status
        uuid assigned_user_id FK
        uuid created_by_id FK
        timestamptz created_at
        timestamptz updated_at
    }

    COMMENTS {
        uuid id PK
        uuid ticket_id FK
        text message
        uuid created_by_id FK
        timestamptz created_at
    }
```

### Cardinality Summary

| Relationship                   | Cardinality | Description                                                               |
| ------------------------------ | ----------- | ------------------------------------------------------------------------- |
| User → Ticket (created_by)    | 1 : N       | One user creates many tickets; every ticket has exactly one creator       |
| User → Ticket (assigned_user) | 1 : N       | One user may be assigned many tickets; a ticket has zero or one assignee  |
| Ticket → Comment              | 1 : N       | One ticket has many comments; every comment belongs to exactly one ticket |
| User → Comment (created_by)   | 1 : N       | One user authors many comments; every comment has exactly one author      |

---

## Database Naming Conventions

| Element            | Convention                   | Example                                 |
| ------------------ | ---------------------------- | --------------------------------------- |
| Tables             | Plural,`snake_case`        | `users`, `tickets`, `comments`    |
| Columns            | `snake_case`               | `created_by_id`, `assigned_user_id` |
| Primary keys       | `id`                       | `tickets.id`                          |
| Foreign keys       | `<referenced_entity>_id`   | `created_by_id`, `ticket_id`        |
| Enum types         | `<entity>_<attribute>`     | `ticket_status`, `ticket_priority`  |
| Indexes            | `idx_<table>_<column(s)>`  | `idx_tickets_status`                  |
| Unique constraints | `uniq_<table>_<column(s)>` | `uniq_users_email`                    |
| Check constraints  | `chk_<table>_<rule>`       | `chk_tickets_title_not_empty`         |
| Boolean columns    | `is_` or `has_` prefix   | `is_active`, `is_staff`             |
| Timestamps         | `_at` suffix               | `created_at`, `updated_at`          |

---

## Enum Definitions

### `ticket_status`

Represents the workflow state of a support ticket (FR-15, FR-16).

| Value           | Display Label | Terminal      | Description                                       |
| --------------- | ------------- | ------------- | ------------------------------------------------- |
| `open`        | Open          | No            | Ticket created; awaiting work (default on create) |
| `in_progress` | In Progress   | No            | Ticket is actively being worked on                |
| `resolved`    | Resolved      | No            | Work completed; pending closure                   |
| `closed`      | Closed        | **Yes** | Ticket fully completed; read-only                 |
| `cancelled`   | Cancelled     | **Yes** | Ticket withdrawn; read-only                       |

**Allowed transitions** (enforced in application service layer, not DB trigger):

| From            | To                             |
| --------------- | ------------------------------ |
| `open`        | `in_progress`, `cancelled` |
| `in_progress` | `resolved`, `cancelled`    |
| `resolved`    | `closed`                     |

All other transitions are rejected (BR-05, BR-06).

---

### `ticket_priority`

Represents urgency of a support ticket (DD-04).

| Value        | Display Label | Sort Order            |
| ------------ | ------------- | --------------------- |
| `low`      | Low           | 1                     |
| `medium`   | Medium        | 2 (default on create) |
| `high`     | High          | 3                     |
| `critical` | Critical      | 4                     |

---

## Entity Definitions

### Entity: `users`

#### Purpose

Stores pre-populated internal employee accounts used for authentication, ticket creation, assignment, and comment authorship. This entity is the Django `AUTH_USER_MODEL`. User management (create, update, delete via API) is out of scope (BR-10); records are loaded via seed data.

#### Fields

| Field          | Data Type        | Nullable | Default               | Constraints             | Description                              |
| -------------- | ---------------- | -------- | --------------------- | ----------------------- | ---------------------------------------- |
| `id`         | `UUID`         | No       | Generated (UUID v4)   | Primary key             | Unique identifier                        |
| `email`      | `VARCHAR(254)` | No       | —                    | Unique; not empty       | Login identifier and display contact     |
| `first_name` | `VARCHAR(150)` | No       | `''`                | Max 150 chars           | User given name                          |
| `last_name`  | `VARCHAR(150)` | No       | `''`                | Max 150 chars           | User family name                         |
| `password`   | `VARCHAR(128)` | No       | —                    | Hashed value only       | Django-compatible password hash (PBKDF2) |
| `is_active`  | `BOOLEAN`      | No       | `TRUE`              | —                      | Inactive users cannot authenticate       |
| `is_staff`   | `BOOLEAN`      | No       | `FALSE`             | —                      | Django admin access flag                 |
| `created_at` | `TIMESTAMPTZ`  | No       | Current UTC timestamp | Immutable after insert  | Record creation time                     |
| `updated_at` | `TIMESTAMPTZ`  | No       | Current UTC timestamp | Updated on modification | Last modification time                   |

#### Relationships

| Relationship        | Type        | Target       | FK Column                    | On Delete |
| ------------------- | ----------- | ------------ | ---------------------------- | --------- |
| Creates tickets     | One-to-many | `tickets`  | `tickets.created_by_id`    | PROTECT   |
| Assigned to tickets | One-to-many | `tickets`  | `tickets.assigned_user_id` | SET NULL  |
| Authors comments    | One-to-many | `comments` | `comments.created_by_id`   | PROTECT   |

---

### Entity: `tickets`

#### Purpose

Stores internal support requests with workflow state, priority, assignment, and audit metadata. Central entity of the system (FR-01 through FR-09, FR-15 through FR-19).

#### Fields

| Field                | Data Type           | Nullable      | Default               | Constraints                          | Description                                              |
| -------------------- | ------------------- | ------------- | --------------------- | ------------------------------------ | -------------------------------------------------------- |
| `id`               | `UUID`            | No            | Generated (UUID v4)   | Primary key                          | Unique identifier                                        |
| `title`            | `VARCHAR(200)`    | No            | —                    | Not empty after trim; max 200 chars  | Short summary of the request (BR-02)                     |
| `description`      | `TEXT`            | No            | —                    | Not empty after trim; max 5000 chars | Detailed explanation of the issue                        |
| `priority`         | `ticket_priority` | No            | `medium`            | Valid enum value                     | Urgency indicator (DD-04)                                |
| `status`           | `ticket_status`   | No            | `open`              | Valid enum value                     | Current workflow state (A-02)                            |
| `assigned_user_id` | `UUID`            | **Yes** | `NULL`              | FK →`users.id`                    | User responsible for the ticket; optional (DD-05, EC-06) |
| `created_by_id`    | `UUID`            | No            | —                    | FK →`users.id`; immutable         | User who created the ticket (BR-03)                      |
| `created_at`       | `TIMESTAMPTZ`     | No            | Current UTC timestamp | Immutable after insert               | Ticket creation time (BR-03)                             |
| `updated_at`       | `TIMESTAMPTZ`     | No            | Current UTC timestamp | Updated on every modification        | Last modification time (BR-04)                           |

#### Relationships

| Relationship     | Type        | Target       | FK Column              | On Delete                   |
| ---------------- | ----------- | ------------ | ---------------------- | --------------------------- |
| Created by user  | Many-to-one | `users`    | `created_by_id`      | PROTECT                     |
| Assigned to user | Many-to-one | `users`    | `assigned_user_id`   | SET NULL                    |
| Has comments     | One-to-many | `comments` | `comments.ticket_id` | CASCADE (from comment side) |

#### Business-Driven Field Rules

| Rule                                                           | Enforcement                       |
| -------------------------------------------------------------- | --------------------------------- |
| `created_by_id` not user-editable                            | Application service layer         |
| `created_at` not user-editable                               | Application service layer         |
| `updated_at` refreshed on every successful write             | Application service layer         |
| Terminal states (`closed`, `cancelled`) reject field edits | Application service layer (DD-06) |
| CSV export scoped to`created_by_id`                          | Application service layer (BR-09) |

---

### Entity: `comments`

#### Purpose

Stores collaboration messages attached to support tickets (FR-10 through FR-14). Comments provide an audit trail of discussion and cannot exist without a parent ticket (BR-07, BR-08).

#### Fields

| Field             | Data Type       | Nullable | Default               | Constraints                          | Description                     |
| ----------------- | --------------- | -------- | --------------------- | ------------------------------------ | ------------------------------- |
| `id`            | `UUID`        | No       | Generated (UUID v4)   | Primary key                          | Unique identifier               |
| `ticket_id`     | `UUID`        | No       | —                    | FK →`tickets.id`                  | Parent ticket reference (BR-07) |
| `message`       | `TEXT`        | No       | —                    | Not empty after trim; max 2000 chars | Comment body text               |
| `created_by_id` | `UUID`        | No       | —                    | FK →`users.id`; immutable         | Author of the comment           |
| `created_at`    | `TIMESTAMPTZ` | No       | Current UTC timestamp | Immutable after insert               | Comment creation time           |

#### Relationships

| Relationship      | Type        | Target      | FK Column         | On Delete |
| ----------------- | ----------- | ----------- | ----------------- | --------- |
| Belongs to ticket | Many-to-one | `tickets` | `ticket_id`     | CASCADE   |
| Authored by user  | Many-to-one | `users`   | `created_by_id` | PROTECT   |

#### Business-Driven Field Rules

| Rule                                       | Enforcement                        |
| ------------------------------------------ | ---------------------------------- |
| Comment requires existing ticket           | FK constraint + service validation |
| Empty message rejected                     | Application validation (EC-13)     |
| Comments allowed on terminal-state tickets | Application service layer (DD-07)  |

---

## Relationships

### Relationship Detail Table

| #    | Parent Entity | Child Entity | Cardinality | FK Column                    | On Delete          | Rationale                                                     |
| ---- | ------------- | ------------ | ----------- | ---------------------------- | ------------------ | ------------------------------------------------------------- |
| R-01 | `users`     | `tickets`  | 1 : N       | `tickets.created_by_id`    | **PROTECT**  | Preserve creator audit trail; users not deleted in scope      |
| R-02 | `users`     | `tickets`  | 1 : N       | `tickets.assigned_user_id` | **SET NULL** | Assignment cleared if user deactivated; user record preserved |
| R-03 | `tickets`   | `comments` | 1 : N       | `comments.ticket_id`       | **CASCADE**  | Comments cannot exist without ticket (BR-07)                  |
| R-04 | `users`     | `comments` | 1 : N       | `comments.created_by_id`   | **PROTECT**  | Preserve comment authorship                                   |

### Relationship Diagram (Foreign Key View)

```mermaid
flowchart LR
    subgraph users["users"]
        U_ID["id (PK)"]
    end

    subgraph tickets["tickets"]
        T_ID["id (PK)"]
        T_CREATED["created_by_id (FK)"]
        T_ASSIGNED["assigned_user_id (FK)"]
    end

    subgraph comments["comments"]
        C_ID["id (PK)"]
        C_TICKET["ticket_id (FK)"]
        C_AUTHOR["created_by_id (FK)"]
    end

    T_CREATED -->|PROTECT| U_ID
    T_ASSIGNED -->|SET NULL| U_ID
    C_TICKET -->|CASCADE| T_ID
    C_AUTHOR -->|PROTECT| U_ID
```

---

## Primary Keys

| Table        | Primary Key | Type     | Generation                                  |
| ------------ | ----------- | -------- | ------------------------------------------- |
| `users`    | `id`      | `UUID` | Application-generated UUID v4 before insert |
| `tickets`  | `id`      | `UUID` | Application-generated UUID v4 before insert |
| `comments` | `id`      | `UUID` | Application-generated UUID v4 before insert |

### Primary Key Rules

- All primary keys are non-null, unique, and immutable.
- UUIDs are used for all externally exposed identifiers (no sequential integers on public APIs).
- No composite primary keys in v1.

---

## Foreign Keys

| Table        | Column               | References     | Nullable | On Delete | On Update |
| ------------ | -------------------- | -------------- | -------- | --------- | --------- |
| `tickets`  | `created_by_id`    | `users.id`   | No       | PROTECT   | CASCADE   |
| `tickets`  | `assigned_user_id` | `users.id`   | Yes      | SET NULL  | CASCADE   |
| `comments` | `ticket_id`        | `tickets.id` | No       | CASCADE   | CASCADE   |
| `comments` | `created_by_id`    | `users.id`   | No       | PROTECT   | CASCADE   |

### Foreign Key Rules

- Every foreign key column is indexed (see Indexing Strategy).
- `assigned_user_id` is the only nullable foreign key — represents unassigned tickets.
- Referential integrity is enforced at the database level; business rules (e.g., valid active user) are additionally enforced in the service layer.

---

## Constraints

### Table-Level Constraints

#### `users`

| Constraint Name               | Type        | Definition                  |
| ----------------------------- | ----------- | --------------------------- |
| `pk_users`                  | Primary key | `id`                      |
| `uniq_users_email`          | Unique      | `email`                   |
| `chk_users_email_not_empty` | Check       | `length(trim(email)) > 0` |

#### `tickets`

| Constraint Name                        | Type        | Definition                                                                         |
| -------------------------------------- | ----------- | ---------------------------------------------------------------------------------- |
| `pk_tickets`                         | Primary key | `id`                                                                             |
| `fk_tickets_created_by`              | Foreign key | `created_by_id` → `users.id` ON DELETE PROTECT                                |
| `fk_tickets_assigned_user`           | Foreign key | `assigned_user_id` → `users.id` ON DELETE SET NULL                            |
| `chk_tickets_title_not_empty`        | Check       | `length(trim(title)) > 0`                                                        |
| `chk_tickets_title_max_length`       | Check       | `length(title) <= 200`                                                           |
| `chk_tickets_description_not_empty`  | Check       | `length(trim(description)) > 0`                                                  |
| `chk_tickets_description_max_length` | Check       | `length(description) <= 5000`                                                    |
| `chk_tickets_status_valid`           | Check       | `status` IN (`open`, `in_progress`, `resolved`, `closed`, `cancelled`) |
| `chk_tickets_priority_valid`         | Check       | `priority` IN (`low`, `medium`, `high`, `critical`)                      |

#### `comments`

| Constraint Name                     | Type        | Definition                                          |
| ----------------------------------- | ----------- | --------------------------------------------------- |
| `pk_comments`                     | Primary key | `id`                                              |
| `fk_comments_ticket`              | Foreign key | `ticket_id` → `tickets.id` ON DELETE CASCADE   |
| `fk_comments_created_by`          | Foreign key | `created_by_id` → `users.id` ON DELETE PROTECT |
| `chk_comments_message_not_empty`  | Check       | `length(trim(message)) > 0`                       |
| `chk_comments_message_max_length` | Check       | `length(message) <= 2000`                         |

### Constraints Enforced in Application Layer (Not DB)

| Rule                                            | Reason                                                                     |
| ----------------------------------------------- | -------------------------------------------------------------------------- |
| Workflow transition validation                  | Transition matrix is application logic (BR-05); avoids complex DB triggers |
| Terminal state edit prohibition                 | `closed`/`cancelled` field edits rejected in service layer (DD-06)     |
| `created_by_id` / `created_at` immutability | Enforced in services and serializers (BR-03)                               |
| CSV export creator scope                        | Enforced in export service (BR-09)                                         |
| Assignment to active user only                  | `is_active = TRUE` checked in service layer                              |

---

## Indexing Strategy

### Index Definitions

#### `users`

| Index Name           | Columns   | Type             | Purpose                    |
| -------------------- | --------- | ---------------- | -------------------------- |
| `pk_users`         | `id`    | Primary (B-tree) | Primary key lookups        |
| `uniq_users_email` | `email` | Unique (B-tree)  | Login by email; uniqueness |

#### `tickets`

| Index Name                       | Columns              | Type             | Purpose                                              |
| -------------------------------- | -------------------- | ---------------- | ---------------------------------------------------- |
| `pk_tickets`                   | `id`               | Primary (B-tree) | Primary key lookups                                  |
| `idx_tickets_status`           | `status`           | B-tree           | Filter by status (FR-21)                             |
| `idx_tickets_priority`         | `priority`         | B-tree           | Filter by priority (FR-22)                           |
| `idx_tickets_created_by_id`    | `created_by_id`    | B-tree           | Filter by creator (FR-24); CSV export (FR-27)        |
| `idx_tickets_assigned_user_id` | `assigned_user_id` | B-tree           | Filter by assignee (FR-23)                           |
| `idx_tickets_created_at`       | `created_at`       | B-tree (DESC)    | Default sort: newest first                           |
| `idx_tickets_title_trgm`       | `title`            | GIN (trigram)    | Case-insensitive partial title search (FR-20, DD-08) |

**Composite index (optional, evaluate during implementation):**

| Index Name                      | Columns                  | Purpose                         |
| ------------------------------- | ------------------------ | ------------------------------- |
| `idx_tickets_status_priority` | `status`, `priority` | Combined filter queries (FR-25) |

#### `comments`

| Index Name                            | Columns                       | Type             | Purpose                                   |
| ------------------------------------- | ----------------------------- | ---------------- | ----------------------------------------- |
| `pk_comments`                       | `id`                        | Primary (B-tree) | Primary key lookups                       |
| `idx_comments_ticket_id`            | `ticket_id`                 | B-tree           | Load comments for ticket detail (FR-14)   |
| `idx_comments_ticket_id_created_at` | `ticket_id`, `created_at` | B-tree           | Chronological comment ordering per ticket |

### Indexing Notes

- Foreign key columns are always indexed per project database standards.
- Title search uses PostgreSQL `pg_trgm` extension with GIN index for `icontains` performance; fall back to B-tree if extension unavailable in environment.
- Monitor query plans as ticket volume grows; add composite indexes based on `EXPLAIN ANALYZE` evidence (P-05).

---

## Data Integrity Rules

| ID    | Rule                                                                             | Source       | Enforcement                        |
| ----- | -------------------------------------------------------------------------------- | ------------ | ---------------------------------- |
| DI-01 | Every ticket has a non-empty title and description                               | BR-02        | DB check + service validation      |
| DI-02 | Every ticket has a valid`created_by_id` referencing an existing user           | BR-03        | FK constraint                      |
| DI-03 | `created_by_id` and `created_at` on tickets are immutable                    | BR-03        | Service layer                      |
| DI-04 | `updated_at` on tickets reflects last modification                             | BR-04        | Service layer                      |
| DI-05 | `assigned_user_id` must reference an existing user when not null               | BR-11        | FK constraint + service validation |
| DI-06 | Status transitions follow allowed matrix only                                    | BR-05, BR-06 | Service layer                      |
| DI-07 | Every comment has a non-empty message                                            | EC-13        | DB check + service validation      |
| DI-08 | Every comment references an existing ticket                                      | BR-07, BR-08 | FK constraint                      |
| DI-09 | Comments cannot exist without a ticket                                           | BR-07        | FK + CASCADE delete                |
| DI-10 | CSV export includes only tickets matching`created_by_id` of authenticated user | BR-09        | Service layer                      |
| DI-11 | User email is unique across the system                                           | A-01         | Unique constraint                  |
| DI-12 | Enum fields contain only defined values                                          | DD-04        | DB check or PostgreSQL enum type   |
| DI-13 | Deleting a user record is prohibited while referenced as creator                 | BR-10        | ON DELETE PROTECT                  |
| DI-14 | Terminal tickets (`closed`, `cancelled`) reject field modifications          | DD-06        | Service layer                      |

---

## Audit Fields

### Audit Field Summary

| Entity       | Created Timestamp | Updated Timestamp | Created By        | Updated By | Change History Table |
| ------------ | ----------------- | ----------------- | ----------------- | ---------- | -------------------- |
| `users`    | `created_at`    | `updated_at`    | —                | —         | No                   |
| `tickets`  | `created_at`    | `updated_at`    | `created_by_id` | —         | No (v1)              |
| `comments` | `created_at`    | —                | `created_by_id` | —         | No                   |

### Audit Rules

| Rule  | Description                                                                          |
| ----- | ------------------------------------------------------------------------------------ |
| AF-01 | `created_at` is set once at insert; never modified                                 |
| AF-02 | `created_by_id` is set once at insert from authenticated user; never modified      |
| AF-03 | `updated_at` on tickets is refreshed on every successful update (any field change) |
| AF-04 | Comments are append-only in v1 — no`updated_at` or edit/delete                    |
| AF-05 | All timestamps stored as`TIMESTAMPTZ` in UTC (DD-13)                               |
| AF-06 | Full field-level change history is out of scope (future enhancement FE-06)           |

### What Constitutes an Audit Trail in v1

- Ticket `created_by_id` + `created_at` identifies who raised the request and when.
- Ticket `updated_at` indicates last activity on the ticket record.
- Comment `created_by_id` + `created_at` records who said what and when.
- Workflow state is reflected in `tickets.status`; transition history is not stored in a separate table in v1.

---

## Migration Strategy

### Principles

| Principle                        | Application                                                                               |
| -------------------------------- | ----------------------------------------------------------------------------------------- |
| Forward-only                     | Migrations applied sequentially; no editing of applied migration files                    |
| One logical change per migration | Easier review and rollback planning                                                       |
| Descriptive names                | e.g.,`0001_initial_users`, `0002_tickets_and_comments`                                |
| Reversible where feasible        | `RunPython` data migrations include `reverse_code`                                    |
| Zero-downtime awareness          | Add nullable columns before backfill for large tables (not expected in v1 initial deploy) |

### Planned Migration Sequence

| Order | Migration            | Description                                                                              |
| ----- | -------------------- | ---------------------------------------------------------------------------------------- |
| 1     | `users` initial    | Create`users` table with UUID PK, email unique, auth fields                            |
| 2     | `tickets` initial  | Create`ticket_status` and `ticket_priority` enums; create `tickets` table with FKs |
| 3     | `comments` initial | Create`comments` table with FKs to `tickets` and `users`                           |
| 4     | Indexes              | Add search and filter indexes (may be combined with table creation)                      |
| 5     | Extensions           | Enable`pg_trgm` extension for title search index (if used)                             |

### Migration Verification

- Run `makemigrations --check` in CI to detect uncommitted model changes.
- Apply migrations in CI against ephemeral PostgreSQL before merge.
- Document any manual steps (e.g., extension enablement) in README.

---

## Seed Data Strategy

### Purpose

Provide representative data for local development, manual QA, and automated integration tests (NFR-07, R-08).

### Seed Command

- Single management command: `seed_data`
- Idempotent behavior: use `get_or_create` keyed on natural identifiers (email for users); document reset procedure for clean re-seed

### Seed Users

| # | Email                 | First Name | Last Name | Role Intent               |
| - | --------------------- | ---------- | --------- | ------------------------- |
| 1 | `alice@company.com` | Alice      | Johnson   | Ticket creator / employee |
| 2 | `bob@company.com`   | Bob        | Smith     | Support assignee          |
| 3 | `carol@company.com` | Carol      | Williams  | Support assignee          |
| 4 | `dave@company.com`  | Dave       | Brown     | Ticket creator / employee |

- All seed users: `is_active = TRUE`
- Passwords: strong known test passwords documented in README (development only; never in production)

### Seed Tickets

Minimum **one ticket per workflow status** to support QA and workflow testing:

| # | Title (example)               | Status          | Priority     | Created By | Assigned To |
| - | ----------------------------- | --------------- | ------------ | ---------- | ----------- |
| 1 | VPN access not working        | `open`        | `high`     | alice      | bob         |
| 2 | Laptop running slowly         | `in_progress` | `medium`   | dave       | carol       |
| 3 | Software license renewal      | `resolved`    | `low`      | alice      | bob         |
| 4 | Monitor replacement complete  | `closed`      | `low`      | dave       | carol       |
| 5 | Duplicate ticket — withdrawn | `cancelled`   | `medium`   | alice      | —          |
| 6 | New hire setup request        | `open`        | `critical` | dave       | —          |

### Seed Comments

| Ticket                     | Comments                           | Purpose                                     |
| -------------------------- | ---------------------------------- | ------------------------------------------- |
| Ticket 2 (`in_progress`) | 2–3 comments from different users | Multi-author comment thread                 |
| Ticket 4 (`closed`)      | 1 comment after closure            | Verify comments on terminal tickets (DD-07) |
| Ticket 1 (`open`)        | 0 comments                         | Empty comment state in UI                   |

### Seed Data Coverage Matrix

| Scenario                     | Covered By                       |
| ---------------------------- | -------------------------------- |
| All workflow states          | Tickets 1–5                     |
| Unassigned ticket            | Tickets 5, 6                     |
| All priority values          | Tickets across set               |
| Multiple creators            | alice, dave                      |
| Multiple assignees           | bob, carol                       |
| Comments on active ticket    | Ticket 2                         |
| Comments on closed ticket    | Ticket 4                         |
| CSV export (alice's tickets) | Tickets 1, 3, 5 created by alice |
| Empty comments               | Ticket 1                         |

### Seed Execution

```text
# Documented in README (not executed here)
docker compose exec backend python manage.py seed_data
```

---

## Data Dictionary

Quick reference of all columns across entities.

| Table        | Column               | Type            | Nullable | Default | FK         | Indexed         |
| ------------ | -------------------- | --------------- | -------- | ------- | ---------- | --------------- |
| `users`    | `id`               | UUID            | No       | gen     | —         | PK              |
| `users`    | `email`            | VARCHAR(254)    | No       | —      | —         | Unique          |
| `users`    | `first_name`       | VARCHAR(150)    | No       | `''`  | —         | No              |
| `users`    | `last_name`        | VARCHAR(150)    | No       | `''`  | —         | No              |
| `users`    | `password`         | VARCHAR(128)    | No       | —      | —         | No              |
| `users`    | `is_active`        | BOOLEAN         | No       | TRUE    | —         | No              |
| `users`    | `is_staff`         | BOOLEAN         | No       | FALSE   | —         | No              |
| `users`    | `created_at`       | TIMESTAMPTZ     | No       | now()   | —         | No              |
| `users`    | `updated_at`       | TIMESTAMPTZ     | No       | now()   | —         | No              |
| `tickets`  | `id`               | UUID            | No       | gen     | —         | PK              |
| `tickets`  | `title`            | VARCHAR(200)    | No       | —      | —         | Trigram         |
| `tickets`  | `description`      | TEXT            | No       | —      | —         | No              |
| `tickets`  | `priority`         | ticket_priority | No       | medium  | —         | Yes             |
| `tickets`  | `status`           | ticket_status   | No       | open    | —         | Yes             |
| `tickets`  | `assigned_user_id` | UUID            | Yes      | NULL    | users.id   | Yes             |
| `tickets`  | `created_by_id`    | UUID            | No       | —      | users.id   | Yes             |
| `tickets`  | `created_at`       | TIMESTAMPTZ     | No       | now()   | —         | Yes             |
| `tickets`  | `updated_at`       | TIMESTAMPTZ     | No       | now()   | —         | No              |
| `comments` | `id`               | UUID            | No       | gen     | —         | PK              |
| `comments` | `ticket_id`        | UUID            | No       | —      | tickets.id | Yes             |
| `comments` | `message`          | TEXT            | No       | —      | —         | No              |
| `comments` | `created_by_id`    | UUID            | No       | —      | users.id   | No              |
| `comments` | `created_at`       | TIMESTAMPTZ     | No       | now()   | —         | Yes (composite) |

---

## Requirement Traceability

| Requirement  | Data Model Element                                                     |
| ------------ | ---------------------------------------------------------------------- |
| FR-01, FR-02 | `tickets` entity with all required fields                            |
| FR-10–FR-14 | `comments` entity                                                    |
| FR-15–FR-17 | `ticket_status` enum + transition rules                              |
| FR-20–FR-25 | Indexes on filter columns; title trigram index                         |
| FR-27, BR-09 | `tickets.created_by_id` for export scope                             |
| FR-29        | Paginated queries against indexed`tickets`                           |
| BR-02        | `chk_tickets_title_not_empty`, `chk_tickets_description_not_empty` |
| BR-03        | `created_by_id`, `created_at` immutability                         |
| BR-07, BR-08 | `comments.ticket_id` NOT NULL FK                                     |
| BR-10        | No user management tables;`users` seeded only                        |
| BR-11        | `fk_tickets_assigned_user` FK constraint                             |

---

## Related Documents

| Document                   | Relationship                                     |
| -------------------------- | ------------------------------------------------ |
| `design-notes.md`        | Architecture and design decisions (DD-01–DD-14) |
| `api-contract.md`        | API field names map to columns documented here   |
| `acceptance-criteria.md` | Validation rules trace to constraints here       |
| `implementation-plan.md` | M-06 creates models; M-05 creates seed data      |

---

## Revision History

| Version | Date       | Author           | Changes                    |
| ------- | ---------- | ---------------- | -------------------------- |
| 1.0     | 2026-07-20 | Development Team | Initial logical data model |

---

*Document status: Approved for implementation (M-06).*
