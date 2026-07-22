# Tool Workflow

## Purpose

This document describes how tools—including AI assistants, IDEs, and
automation—are used throughout the project lifecycle. It establishes a
consistent workflow for developers and reviewers.

## Project Context

The Support Ticket Management System (Django REST API + React SPA) was built as
an AI-assisted, single-contributor project inside **Cursor**. AI was used as a
pair-programmer and reviewer at every phase, always under human direction and
validation. Project conventions are codified as Cursor rules under
`.cursor/rules/` (`project.mdc`, `git.mdc`, `security.mdc`, `code-review.mdc`,
`debugging.mdc`) and are treated as guardrails for both human and AI work.

## Tooling Overview

| Category | Tools |
|----------|-------|
| AI assistant | Cursor agent (planning, code generation, review, docs) |
| Editor / IDE | Cursor |
| Backend | Python 3.14, Django 5.2, DRF, `pytest`, `ruff`, `mypy` config |
| Frontend | React 19, Vite, TypeScript, Vitest, RTL, MSW, `oxlint` |
| Infra | Docker, Docker Compose, PostgreSQL 17 |
| VCS | Git (Conventional Commits per `.cursor/rules/git.mdc`) |
| API docs | `drf-spectacular` (OpenAPI, Swagger UI, ReDoc) |

## Requirement Analysis

- **Tool use:** AI drafted the requirement analysis and acceptance criteria from
  the assessment brief; the human refined scope and edge cases.
- **Outputs:** `requirements-analysis.md`, `acceptance-criteria.md`.
- **Validation:** Requirements were checked for testability and traceability
  (each rule referenced by an ID, e.g. `BR-09`, `DD-06`).

## Planning

- **Tool use:** AI produced a phased implementation plan mapping requirements to
  backend layers, API endpoints, and frontend screens.
- **Outputs:** `implementation-plan.md`.
- **Validation:** Plan reviewed for layering, sequencing (models → selectors →
  services → API → frontend), and coverage of all acceptance criteria.

## Design

- **Tool use:** AI helped design the data model, API contract, UI flows, and
  architecture, iterating on trade-offs (UUID keys, no soft-delete, state
  machine, error envelope).
- **Outputs:** `data-model.md`, `api-contract.md`, `ui-flow.md`,
  `design-notes.md`, `architecture.md`.
- **Validation:** Contract cross-checked against requirements; enums, status
  codes, and error codes fixed as the single source of truth for later phases.

## Code Generation

- **Tool use:** AI generated code layer-by-layer with tight, reviewable prompts
  (one bounded concern per prompt), following the Cursor project rules. Commits
  follow Conventional Commits and one logical change per commit (see `git log`).
- **Guardrails:** Business logic in services (never views/serializers), reads in
  selectors, HTTP concerns in the API layer; no secrets in code; minimal diffs.
- **Outputs:** `backend/` and `frontend/` source; see `ai-prompts/implementation.md`.

## Validation

- **Static checks:** `ruff` (backend), `oxlint` and `tsc -b` (frontend) —
  type-checking and linting on changed files.
- **Runtime checks:** Docker healthchecks (`/api/v1/health/`), manual API
  verification via Swagger UI, and the seed dataset for realistic data.
- **Human review:** Every AI-generated change was read and reconciled against the
  design docs before commit.

## Testing

- **Tool use:** AI generated layered backend tests (`pytest`) and
  behavior-focused frontend tests (Vitest + RTL + MSW), including happy paths,
  validation failures, invalid transitions, search/filter/pagination, CSV export,
  and error handling.
- **Outputs:** `backend/apps/**/tests/`, `frontend/src/**/*.test.tsx`,
  `backend/docs/TESTING.md`, `frontend/docs/TESTING.md`.
- **Validation:** 151 backend tests (~87% coverage, `fail_under=80`) and 56
  frontend tests, all green. See `artifacts/test-results.md`.

## Debugging

- **Approach:** Root-cause-first per `.cursor/rules/debugging.mdc` — reproduce,
  isolate, hypothesize, verify, then apply the smallest fix at the correct layer,
  with a regression test.
- **Tool use:** AI helped isolate issues (e.g. MSW/jsdom blob handling in tests,
  N+1 on comment serialization, alphabetical priority ordering) and proposed
  minimal targeted fixes rather than speculative changes.
- **Outputs:** `artifacts/debugging-notes.md`, `ai-prompts/debugging.md`.

## Code Review

- **Tool use:** AI performed an end-to-end quality review against the API
  contract and Cursor rules, flagging contract gaps, correctness bugs, and dead
  code; the human decided what was in scope (fix vs. document).
- **Outputs:** `artifacts/code-review-notes.md`, `artifacts/review-fixes.md`,
  `ai-prompts/code-review.md`.
- **Validation:** Each accepted finding was fixed with a test and re-run through
  the full suite.

## Documentation

- **Tool use:** AI drafted and updated project documentation grounded in the
  actual code (README, per-area TESTING docs, artifacts, and this workflow).
- **Outputs:** `README.md`, `candidate-info.md`, this file, `artifacts/*`,
  `ai-prompts/*`.
- **Validation:** Commands, ports, endpoints, and file paths were verified
  against the repository before finalizing.

## Lessons Learned

- **Bounded prompts win.** One concern per prompt produced small, reviewable
  diffs and made AI output easy to validate.
- **Design docs as contracts.** Fixing enums, status codes, and the error
  envelope early kept backend and frontend consistent and made later reviews
  mechanical.
- **AI is strongest with guardrails.** The Cursor rules (layering, security,
  Conventional Commits) meaningfully improved the consistency of generated code.
- **Human judgment on scope.** AI surfaced many possible changes; the human
  distinguished genuine inconsistencies (fix now) from new features (document as
  limitations) to respect scope.
