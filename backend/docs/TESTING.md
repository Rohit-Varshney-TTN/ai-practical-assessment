# Backend testing

## Running tests

From the `backend/` directory with dev dependencies installed:

```bash
pip install -r requirements-dev.txt
pytest
```

With coverage report (HTML + terminal):

```bash
pytest --cov=apps --cov=config --cov-report=term-missing --cov-report=html
```

Open `htmlcov/index.html` for the interactive coverage report.

## Configuration

| File | Purpose |
|------|---------|
| `requirements-dev.txt` | `pytest`, `pytest-django`, `pytest-cov` |
| `pyproject.toml` | Pytest defaults, coverage `source`, `fail_under=80` |
| `config/settings/test.py` | SQLite in-memory DB, fast password hasher, throttling disabled |
| `conftest.py` | Shared fixtures: `alice`, `bob`, `inactive_user`, `api_client`, `auth_client` |

## Test layout

Tests live beside each Django app under `apps/<app>/tests/`:

| Layer | Typical files | What is asserted |
|-------|---------------|------------------|
| Models | `test_models.py` | Constraints, `full_clean`, `__str__`, on-delete behaviour |
| Selectors | `test_selectors.py` | QuerySet results, ordering, filter helpers |
| Services | `test_services.py` | Business rules, workflow side effects, domain exceptions |
| State machine | `test_workflow.py` | Allowed/blocked transitions, terminal states |
| Serializers | `test_serializers.py` | Input validation, delegation to services |
| API | `tests/api/test_*.py` | HTTP status, error envelope, pagination, auth |

## Approach

1. **Isolated & deterministic** — Each test uses the in-memory SQLite database (rolled back per test). No external network or time dependencies.
2. **Arrange–Act–Assert** — Data is created via services or fixtures; assertions target observable outcomes.
3. **Layered coverage** — Workflow rules are tested in `test_workflow.py` and services; API tests verify HTTP mapping only.
4. **Error envelope** — API tests assert `error.code`, `error.message`, and status codes per `api-contract.md`.
5. **Mixed runners** — Existing `django.test.TestCase` / `APITestCase` suites coexist with `pytest` markers; both run under `pytest`.

## Fixtures (`conftest.py`)

- `alice` / `bob` — Standard authenticated users
- `inactive_user` — Excluded from user list API
- `api_client` — Unauthenticated DRF client
- `auth_client` — Client authenticated as Alice

## Coverage targets

Configured in `pyproject.toml` (`fail_under = 80`). Omitted paths: migrations, test modules, `manage.py`.

Per `test-strategy.md` aspirational targets: services 90%, selectors 85%, API 80%, serializers 80%, models 75%.
