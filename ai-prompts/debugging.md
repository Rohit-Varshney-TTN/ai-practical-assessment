# AI Prompts — Debugging

## Purpose

Concise history of the AI prompts used for debugging. Debugging occurred within
the testing and review phases; prompts followed a root-cause-first approach
(reproduce → isolate → hypothesize → verify → minimal fix + regression test).

## Prompt History

1. **CSV export test failure** — "The ticket-list export test can't run under
   MSW/jsdom. Find the root cause and apply the smallest fix without weakening
   the other tests." → Root cause: XHR `blob` response type unsupported by the
   MSW/jsdom bridge; fix: partially mock only `exportTicketsCsv`.
2. **Wrong priority sort order** — "`?ordering=priority` returns alphabetical
   order instead of by severity — why, and what's the minimal fix?" → Root cause:
   ordering applied to the raw `CharField`; fix: annotate a severity rank from
   `TicketPriority.sort_order`.
3. **Extra query per comment** — "Serializing comments seems to issue an extra
   query each. Confirm the N+1 and fix it minimally." → Root cause:
   `source="ticket.id"` traverses the relation; fix: read the raw `ticket_id` FK
   column.
4. **Mislabeled error code** — "A `405` response comes back with
   `code: VALIDATION_ERROR`. Correct the fallback so the code matches the
   exception." → Fix: derive code from the exception's `default_code`.

## Outputs

`artifacts/debugging-notes.md` (full symptom → root cause → resolution write-ups);
fixes verified by regression tests in `artifacts/review-fixes.md`.

## Notes

Prompts explicitly asked for evidence and the smallest correct fix at the right
layer, avoiding speculative changes, per `.cursor/rules/debugging.mdc`.
