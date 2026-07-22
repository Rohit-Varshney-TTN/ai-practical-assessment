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

> To be completed during implementation.

## Contributing

> To be completed during implementation.

## License

> To be completed during implementation.
