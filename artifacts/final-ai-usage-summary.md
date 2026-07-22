# Final AI Usage Summary

## Purpose

This artifact documents how AI tools were used throughout the project. It
provides transparency for reviewers and stakeholders regarding AI-assisted
development activities.

## Overview

The Support Ticket Management System was built AI-assisted end-to-end using the
**Cursor** agent as a pair-programmer and reviewer. AI accelerated planning,
design, code generation, testing, debugging, review, and documentation, while a
human directed scope, validated every change against the design contracts and
Cursor project rules, and made all accept/reject decisions. AI was used to
augment—not replace—engineering judgment.

## Tools Used

| Tool | Role |
|------|------|
| Cursor agent | Planning, design drafting, code generation, test generation, review, documentation |
| Cursor rules (`.cursor/rules/*.mdc`) | Guardrails: architecture, security, git, code-review, debugging conventions |
| `pytest` / Vitest + RTL + MSW | Automated validation of AI-generated code |
| `ruff` / `oxlint` / `tsc` | Static checks on generated code |
| Docker / Compose | Runtime validation (healthchecks, seeded data) |
| `drf-spectacular` | Generated OpenAPI docs to cross-check the API contract |

## Usage by Phase

| Phase | How AI was used | Key outputs |
|-------|-----------------|-------------|
| Requirement analysis | Draft requirements & acceptance criteria from the brief | `requirements-analysis.md`, `acceptance-criteria.md` |
| Planning | Phased, layer-by-layer implementation plan | `implementation-plan.md` |
| Design | Data model, API contract, UI flows, architecture/design notes | `data-model.md`, `api-contract.md`, `ui-flow.md`, `design-notes.md` |
| Implementation | Generate code per bounded concern (models → selectors → services → API → frontend) | `backend/`, `frontend/` source |
| Testing | Layered backend tests + behavior-focused frontend tests | `apps/**/tests/`, `src/**/*.test.tsx`, TESTING docs |
| Debugging | Isolate + root-cause issues, propose minimal fixes | `artifacts/debugging-notes.md` |
| Code review | End-to-end review vs. contract & rules; classify fix vs. feature | `artifacts/code-review-notes.md`, `review-fixes.md` |
| Documentation | Draft/refresh docs grounded in actual code | `README.md`, `candidate-info.md`, `tool-workflow.md`, `artifacts/*` |

## Prompts and Workflows

Prompts were kept **bounded** (one concern each) to produce small, reviewable
diffs. A concise, phase-by-phase history of the prompts used is in the
`ai-prompts/` directory:

- `ai-prompts/planning.md`, `design.md`, `implementation.md`, `testing.md`,
  `debugging.md`, `code-review.md`, `documentation.md`

Typical workflow per change: state the goal + constraints → let AI gather context
and propose a minimal change → review against the design docs and rules → run
lint/tests → commit with a Conventional Commit message.

## Human Oversight and Validation

- Every AI-generated change was read and reconciled with `api-contract.md`,
  `data-model.md`, and the Cursor rules before commit.
- Behavior changes shipped with tests; suites were run after each change
  (151 backend, 56 frontend passing).
- Static checks (`ruff`/`oxlint`/`tsc`) and Docker healthchecks were used as
  independent verification.
- The human made all scope calls — notably during review, distinguishing genuine
  inconsistencies (fixed) from new features (documented as limitations).

## Outcomes and Effectiveness

- **Speed:** full lifecycle delivered in a few focused days with consistent
  structure across ~35 commits.
- **Quality:** layered architecture, ~87% backend coverage, standardized error
  handling, and a documented end-to-end review with all findings resolved.
- **Consistency:** enums, status codes, error envelope, and query params stayed
  aligned front-to-back because the contract was fixed early.

## Recommendations

- Keep prompts small and contract-anchored; validate AI output with tests and
  static analysis, never on trust.
- Encode conventions as rules so AI output is consistent by default.
- Run contract-to-implementation checks continuously, not only at the end (this
  would have caught the unrouted transition/health endpoints sooner).
- Wire linters and both test suites into CI to enforce the guardrails
  automatically.

## Notes

No secrets or credentials were generated or committed. AI was not given
autonomous authority over destructive actions; all shell/git actions were
explicit and human-approved.
