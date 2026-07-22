# AI Prompts — Code Review

## Purpose

Concise history of the AI prompts used during code review (2026-07-23).

## Prompt History

1. **End-to-end quality review** — "Review the entire application and perform an
   end-to-end quality review. Verify: Docker setup, environment configuration,
   database migrations, seed command, API endpoints, frontend integration,
   search, filtering, pagination, CSV export, status transitions, comments, and
   error handling. Fix any inconsistencies found, refactor duplicated code where
   appropriate, do not introduce new features, and produce a summary of issues
   found and fixes applied."
2. **Scope triage** (follow-up within the review) — "For each finding, decide
   whether it is a genuine inconsistency to fix now or a new feature to document
   as a limitation; keep diffs minimal and add a regression test for every
   behavior change."
3. **Validation** — "Run the full backend and frontend suites plus build/lint to
   confirm the fixes are green."

## Outputs

`artifacts/code-review-notes.md` (findings by category), `artifacts/review-fixes.md`
(finding → fix → verification). Nine findings resolved; deferred items recorded
under **Known Limitations** in `README.md`.

## Notes

Review was defect-first and anchored to `api-contract.md` and the Cursor rules.
The most significant finding was a contract gap (the status-transition and health
endpoints existed and were tested but were unrouted); these were treated as
inconsistency fixes because they restore documented, already-tested behavior.
