# Project Title

> To be completed during implementation.

## Overview

> To be completed during implementation.

## Technology Stack

> To be completed during implementation.

## Project Structure

> To be completed during implementation.

## Prerequisites

> To be completed during implementation.

## Local Setup

1. Copy environment template: `cp .env.example .env`
2. Start services: `docker compose up --build`
3. Apply migrations: `docker compose exec backend python manage.py migrate`
4. Load seed data: `docker compose exec backend python manage.py seed_data`

## Database Seed Data

The `seed_data` management command loads idempotent development fixtures for users, tickets, and comments (see `data-model.md`).

**Run locally (without Docker):**

```bash
cd backend
python manage.py migrate
python manage.py seed_data
```

**Run in Docker:**

```bash
docker compose exec backend python manage.py seed_data
```

**Options:**

| Option | Description |
|--------|-------------|
| `--password` | Password for newly created users (default: `SEED_USER_PASSWORD` from `.env`, else `ChangeMe123!`) |

The command is safe to run multiple times — it uses `get_or_create` on natural keys (user email, ticket title, comment ticket+author+message).

**Seed users (login with any seeded email):**

| Email | Role | Password (dev) |
|-------|------|----------------|
| alice@company.com | User | `ChangeMe123!` |
| bob@company.com | Staff (admin access) | `ChangeMe123!` |
| carol@company.com | User | `ChangeMe123!` |
| dave@company.com | User | `ChangeMe123!` |

**Reset seed data:** drop and recreate the database, then run `migrate` and `seed_data` again.


## Environment Variables

> To be completed during implementation.

## Running the Application

> To be completed during implementation.

## Running Tests

> To be completed during implementation.

## Docker

> To be completed during implementation.

## API Documentation

OpenAPI schema: `GET /api/v1/schema/` (Swagger UI at `/api/v1/docs/`).

### Ticket list query parameters

`GET /api/v1/tickets/` supports the following query parameters. All filters combine with logical **AND**. Results are always paginated.

#### Pagination

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | integer | `1` | Page number (≥ 1). Pages beyond the last page return an empty `results` array. |
| `page_size` | integer | `25` | Results per page (1–100). |

#### Search

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `search` | string | Case-insensitive partial match on **title or description** | `?search=vpn` |
| `title` | string | Case-insensitive partial match on **title only** | `?title=vpn` |
| `description` | string | Case-insensitive partial match on **description only** | `?description=printer` |

Blank search values return no matches. Search uses SQL `ILIKE` semantics (special characters are treated literally).

#### Filters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `status` | enum | Filter by ticket status (`open`, `in_progress`, `resolved`, `closed`, `cancelled`) | `?status=open` |
| `priority` | enum | Filter by priority (`low`, `medium`, `high`, `critical`) | `?priority=high` |
| `assigned_user` | UUID | Filter by assignee user ID | `?assigned_user={uuid}` |
| `created_by` | UUID | Filter by creator user ID | `?created_by={uuid}` |

Invalid enum values or unknown user IDs return `400 VALIDATION_ERROR`.

#### Ordering

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ordering` | string | `-created_at` | Sort field; prefix `-` for descending |

Allowed values:

| Value | Description |
|-------|-------------|
| `created_at` / `-created_at` | Oldest / newest first |
| `updated_at` / `-updated_at` | Least / most recently updated first |
| `priority` / `-priority` | Priority ascending / descending |
| `title` / `-title` | Alphabetical A–Z / Z–A |

Invalid `ordering` values return `400 VALIDATION_ERROR`.

#### Example

```http
GET /api/v1/tickets/?search=vpn&status=open&priority=high&ordering=-updated_at&page=1&page_size=25
```

### Ticket CSV export

`GET /api/v1/tickets/export/` downloads a CSV file. It accepts the same **search**, **filter**, and **ordering** query parameters as the ticket list endpoint, but export scope is always limited to tickets **created by the authenticated user** (BR-09). Filters cannot expand beyond that scope.

| Response header | Value |
|-----------------|-------|
| `Content-Type` | `text/csv` |
| `Content-Disposition` | `attachment; filename="my-tickets-YYYY-MM-DD.csv"` |

CSV columns: `id`, `title`, `description`, `priority`, `status`, `assigned_user_email`, `created_by_email`, `created_at`, `updated_at`.

```http
GET /api/v1/tickets/export/?status=open&search=vpn&ordering=-updated_at
```

## Contributing

> To be completed during implementation.

## License

> To be completed during implementation.
