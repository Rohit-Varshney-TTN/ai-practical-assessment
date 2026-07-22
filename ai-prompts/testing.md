# AI Prompts — Testing

## Purpose

Concise history of the AI prompts used during testing (2026-07-23).

## Prompt History

1. **Backend suite** — "Implement a comprehensive backend test suite covering
   models, selectors, services, the state machine, serializers, and API
   endpoints. Cover happy paths, validation failures, invalid status
   transitions, search and filtering, pagination, CSV export, and error
   handling. Use `pytest`/`pytest-django`, keep tests isolated and deterministic,
   add a coverage configuration, and explain the approach."
   → `backend/apps/**/tests/`, `backend/docs/TESTING.md`, coverage in
   `pyproject.toml` (`fail_under=80`).

2. **Frontend suite** — "Implement frontend tests for shared components, the
   ticket list and detail pages, the ticket form, the comments component, and the
   search/filter components. Cover rendering, user interactions, form validation,
   loading/empty/error states, and successful and failed API responses. Keep
   tests maintainable and independent, and explain the strategy."
   → `frontend/src/**/*.test.tsx`, `frontend/src/test/` infrastructure,
   `frontend/docs/TESTING.md`.

3. **Coverage verification** — "Run both suites with coverage and report the
   numbers." → 151 backend tests (~87%), 56 frontend tests; see
   `artifacts/test-results.md`.

## Outputs

Backend `pytest` suite + `backend/docs/TESTING.md`; frontend Vitest/RTL/MSW suite
+ `frontend/docs/TESTING.md`; `artifacts/test-results.md`.

## Notes

Guiding principles requested in prompts: test behavior not implementation
(accessible queries), mock at the network boundary (MSW) so the real
hooks/services/axios stack runs, deterministic data via factories, and fail loud
on unmocked requests.
