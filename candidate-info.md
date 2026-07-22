# Candidate Information

**Name:** Rohit Varshney
**Role:** Full Stack Developer (Python / Django / React)
**Primary Technology Stack:** Python, Django, Django REST Framework, React (Vite), PostgreSQL, Docker

**Primary AI Tool Used:** Cursor AI (Agent Mode) for planning, architecture, prompt engineering, and technical guidance

**Project Option Selected:** Support Ticket Management System

**Assessment Start Date:**  18/07/2026
**Submission Date:**  23/07/2026

---

# Project Summary

This project is a production-style Support Ticket Management System built using Django REST Framework for the backend and React (Vite) for the frontend.

The application allows users to:

- Create support tickets
- View and update tickets
- Assign tickets to users
- Manage ticket lifecycle through controlled status transitions
- Add comments to tickets
- Search, filter, and sort tickets
- Export ticket data as CSV
- View responsive user interfaces with proper loading, error, and empty states

The project follows a layered architecture with clear separation of concerns using models, selectors, services, serializers, and API views. It includes structured logging, validation, seed data, Docker-based development, and comprehensive testing.

---

# Tools Used

## Development

- Cursor AI (Agent Mode)
- Visual Studio Code (optional)

## Backend

- Python
- Django
- Django REST Framework
- django-filter
- drf-spectacular

## Frontend

- React
- Vite
- React Router
- Axios
- Material UI

## Database

- PostgreSQL

## Infrastructure

- Docker
- Docker Compose

## Testing

- pytest
- pytest-django
- Frontend testing framework (e.g., Vitest/React Testing Library)

## Version Control

- Git
- GitHub

---

# Setup Summary

The project is designed to run entirely with Docker Compose.

### Prerequisites

- Docker
- Docker Compose

### Setup Steps

1. Clone the repository.
2. Copy `.env.example` to `.env` and update the required environment variables.
3. Start all services:

```bash
docker compose up --build
```

4. Apply database migrations:

```bash
docker compose exec backend python manage.py migrate
```

5. Seed the database:

```bash
docker compose exec backend python manage.py seed_data
```

6. Access the application:

- Frontend: `http://localhost:3000` (or configured port)
- Backend API: `http://localhost:8000`
- API Documentation: `/api/schema/` or `/api/docs/` (if configured)

### Running Tests

Backend:

```bash
pytest
```

Frontend:

```bash
npm test
```

The application is fully containerized, making the development environment reproducible across different systems.
