# AI Prompts — Implementation

## Purpose

Concise history of the AI prompts used during implementation. Prompts were kept
bounded (one concern each) to yield small, reviewable diffs and Conventional
Commits.

## Prompt History

### Backend (2026-07-22)

1. "Set up the Docker environment and project scaffold (compose, Dockerfiles,
   entrypoint, `.env.example`)."
2. "Initialize the Django backend and shared `core` infrastructure: base models
   (UUID + timestamps), enums, exception hierarchy + error codes, standard
   responses, pagination, and request-ID middleware."
3. "Implement the `Ticket` model with constraints, indexes, and enums."
4. "Implement the selector layer (read/query helpers with `select_related`)."
5. "Implement business services (create/update/assign) inside transactions."
6. "Implement the ticket status state machine and transition validation."
7. "Implement DRF serializers that validate input and delegate to services."
8. "Implement the ticket APIs (list/retrieve/create/update) with the standard
   error envelope."
9. "Implement the nested comment APIs (list/create, chronological)."
10. "Add ticket search and filtering (`search`/`title`/`description`/`status`/
    `priority`/`assigned_user`) plus whitelisted ordering."
11. "Implement per-user CSV export honoring the list filters (BR-09)."
12. "Add an idempotent `seed_data` command with development fixtures."

### Frontend (2026-07-22 → 2026-07-23)

13. "Initialize the React/Vite frontend foundation: Axios client (session
    cookies), routing, theme, and types."
14. "Implement the ticket list page with URL-driven search/filter/sort/pagination."
15. "Implement the ticket details page."
16. "Implement the Create and Edit ticket pages with a reusable form component,
    client + server-side validation (React Hook Form)."
17. "Implement the Comments section (chronological list, add comment, loading/
    empty/submission/validation states)."
18. "Implement ticket search, filtering, sorting, and CSV export in the UI;
    persist filter state in URL query params."
19. "Improve overall UX: consistent loading/empty/error/success states,
    confirmation dialogs, responsiveness, accessibility, and shared components —
    without changing business logic."

## Outputs

`backend/` and `frontend/` source (see `git log` for the commit-by-commit trail);
UX consistency documented in `frontend/docs/UI-IMPROVEMENTS.md`.

## Notes

Each change was validated against `api-contract.md`/`data-model.md` and the
Cursor project rules (business logic in services, not views/serializers) before
commit.
