# AI Prompts — Planning

## Purpose

Concise history of the AI prompts used during requirement analysis and planning
(2026-07-20).

## Prompt History

1. **Requirement analysis** — "Analyze the assessment brief for the internal
   support ticket system and produce a requirement analysis: actors, functional
   and business rules (with stable IDs), and non-functional requirements."
   → `requirements-analysis.md`
2. **Acceptance criteria** — "Derive testable acceptance criteria from the
   requirements, one criterion per rule ID, covering happy paths and edge cases."
   → `acceptance-criteria.md`
3. **Implementation plan** — "Produce a phased implementation plan that maps each
   requirement to backend layers (models → selectors → services → API) and
   frontend screens, sequenced for incremental, reviewable delivery."
   → `implementation-plan.md`

## Outputs

`requirements-analysis.md`, `acceptance-criteria.md`, `implementation-plan.md`.

## Notes

Prompts emphasized traceability (rule IDs such as `BR-09`, `DD-06`,
`FR-15–FR-19`) so later design, code, and tests could reference the same
identifiers. Human refined scope and edge cases before accepting.
