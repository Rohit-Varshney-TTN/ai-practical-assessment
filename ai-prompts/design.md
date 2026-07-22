# AI Prompts — Design

## Purpose

Concise history of the AI prompts used during design (2026-07-20).

## Prompt History

1. **Architecture & design notes** — "Design a layered architecture (API →
   services → selectors → models) for the ticket system; capture key decisions:
   UUID keys, timestamps, no soft-delete, status state machine, and a standard
   error envelope." → `design-notes.md`, `architecture.md`
2. **Data model** — "Define the data model: `User`, `Ticket`, `Comment` — fields,
   enums (status/priority), constraints, indexes, and relationships; document
   design decisions with IDs." → `data-model.md`
3. **API contract** — "Specify the REST contract under `/api/v1/`: endpoints,
   methods, request/response shapes, pagination, filtering/ordering params, the
   error envelope, and the full error-code table." → `api-contract.md`
4. **UI flows** — "Describe the SPA screen flows for list, detail, create, edit,
   and comments, including loading/empty/error/success states." → `ui-flow.md`
5. **Test strategy** — "Define the testing strategy and coverage targets for
   backend and frontend, mapped to the layers and acceptance criteria."
   → `test-strategy.md`

## Outputs

`design-notes.md`, `architecture.md`, `data-model.md`, `api-contract.md`,
`ui-flow.md`, `test-strategy.md`.

## Notes

The API contract, enums, status codes, and error envelope were fixed here and
treated as the single source of truth for implementation and review, which kept
backend and frontend aligned.
