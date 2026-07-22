# AI Prompts — Documentation

## Purpose

Concise history of the AI prompts used during documentation (2026-07-23).

## Prompt History

1. **Per-area testing docs** (during the testing phase) — "Explain the testing
   approach/strategy after implementation." → `backend/docs/TESTING.md`,
   `frontend/docs/TESTING.md`.
2. **UX documentation** (during the UX pass) — "Document the UI improvements
   made, noting that no business logic changed." → `frontend/docs/UI-IMPROVEMENTS.md`.
3. **Final documentation pass** — "Complete all remaining project documentation.
   Update `README.md`, `candidate-info.md`, and `tool-workflow.md`. Populate the
   artifacts directory (`debugging-notes`, `code-review-notes`, `review-fixes`,
   `reflection`, `final-ai-usage-summary`, `pr-description`, `test-results`) and
   the ai-prompts directory with a concise history of prompts across planning,
   implementation, testing, debugging, and documentation. The README must cover
   overview, features, tech stack, architecture, setup, Docker, env vars,
   migrations, seeding, tests, API docs, project structure, assumptions, and
   known limitations."

## Outputs

`README.md`, `candidate-info.md`, `tool-workflow.md`, all `artifacts/*.md`, and
all `ai-prompts/*.md`.

## Notes

Documentation prompts required grounding in the actual repository: commands,
ports, endpoints, coverage numbers, and file paths were verified against the code
(git log, `requirements.txt`, running the test suites) before finalizing, and no
personal identity details were fabricated in `candidate-info.md`.
