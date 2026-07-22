# Reflection

## Purpose

This artifact captures retrospective observations about the development process,
decisions made, and areas for improvement. It supports continuous learning and
process refinement.

## Session or Milestone Reference

Full project lifecycle for the Support Ticket Management System (2026-07-20 →
2026-07-23): planning/design → backend → frontend → tests → end-to-end review →
documentation. AI-assisted throughout in Cursor.

## What Went Well

- **Design-first paid off.** Locking the data model, API contract, enums, and
  error envelope early kept the backend and frontend consistent and made the
  final review largely mechanical (compare code to contract).
- **Clean layering held up.** Business logic stayed in services, reads in
  selectors, and HTTP concerns in the API layer, so bugs were easy to localize
  and fix at the right layer.
- **Layered tests caught real issues.** 151 backend + 56 frontend tests gave
  confidence to refactor; the review's behavior changes each shipped with a
  regression test.
- **Small, reviewable commits.** Conventional Commits and one-concern-per-change
  produced a readable history and simple diffs.

## What Could Be Improved

- **Contract vs. implementation drift.** The transition and health endpoints were
  designed and documented but never routed; earlier contract-to-route checks
  would have caught this before the final review.
- **Lint enforcement lagged.** `ruff` was configured but never installed/run, so
  its isort ordering diverged from the committed style. Wire linters into CI from
  the start.
- **Frontend coverage is uneven.** Feature components are well tested but
  wrappers/layouts/providers are not; a couple of thin smoke tests would round
  this out.
- **Production path deferred.** No gunicorn/nginx/prod compose; fine for the
  assessment but a real gap for deployment.

## Key Decisions

- **Session auth over JWT** for this build (same-site SPA), documenting the
  contract's JWT endpoints as not-implemented rather than half-building them.
- **No hard deletes** — retire tickets via `cancelled` status to preserve history.
- **UUID primary keys + timestamps** via shared base models.
- **Fix vs. feature discipline in review** — restore documented/tested behavior
  (transition, health) as fixes; defer genuinely new work (status UI, throttling)
  as documented limitations.
- **Narrow test mocks** — mock only the un-serializable `blob` export call, not
  the whole module.

## Lessons Learned

- Treat design docs as executable contracts and verify code against them
  routinely, not just at the end.
- AI is most effective with tight, bounded prompts and explicit guardrails
  (project rules); it surfaces many options, but humans must own scope.
- Enums whose lexical and semantic order differ (priority) need explicit ranks.
- Prefer `<fk>_id` over `<fk>.id` in serializers to avoid N+1.

## Action Items

- [ ] Add a production serving path (gunicorn + nginx + `docker-compose.prod.yml`).
- [ ] Wire `ruff`, `pip-audit`, `npm audit`, and both test suites into CI.
- [ ] Implement the frontend status-transition UI against the existing endpoint.
- [ ] Add request throttling to activate the existing `429` handling.
- [ ] Backfill smoke tests for frontend wrappers/layouts.

## Notes

Scope boundaries and intentional omissions are recorded under **Known
Limitations** in `README.md`; AI usage detail is in `final-ai-usage-summary.md`.
