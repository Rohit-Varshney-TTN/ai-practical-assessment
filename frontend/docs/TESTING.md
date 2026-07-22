# Frontend Testing Strategy

This document explains how the React frontend is tested, why the approach was
chosen, and how to run and extend the suite.

## Stack

| Tool | Purpose |
|------|---------|
| **Vitest** | Test runner (shares Vite's transform pipeline and `@` alias) |
| **React Testing Library** | Render components and assert on the accessible DOM |
| **@testing-library/user-event** | Realistic user interactions (typing, clicking, selecting) |
| **@testing-library/jest-dom** | Expressive DOM matchers (`toBeInTheDocument`, `toBeDisabled`, …) |
| **MSW (Mock Service Worker)** | Intercept HTTP at the network boundary so the real service/hook/axios stack runs unchanged |
| **jsdom** | Browser-like DOM environment |

This mirrors the stack agreed in the repository-level `test-strategy.md`.

## Commands

```bash
npm test              # run the suite once
npm run test:watch    # watch mode during development
npm run test:coverage # run with a V8 coverage report (text + html + lcov)
```

Coverage HTML is written to `frontend/coverage/`.

## Guiding Principles

1. **Test behaviour, not implementation.** Queries prefer accessible roles and
   text (`getByRole`, `getByLabelText`) over class names or test IDs, so tests
   survive refactors and double as accessibility checks.
2. **Mock at the network boundary, not the module boundary.** MSW lets the real
   hooks, services, and axios interceptors execute, so a test failure reflects a
   real user-visible regression rather than a broken mock.
3. **Independent and deterministic.** Handlers reset after every test
   (`server.resetHandlers()`), mocks are cleared/restored between tests, and all
   data comes from deterministic factories — no shared mutable state, no clocks,
   no random values.
4. **Fail loud on the unexpected.** MSW runs with `onUnhandledRequest: "error"`,
   so an accidental call to an unmocked endpoint fails the test instead of
   silently passing.

## Test Infrastructure (`src/test/`)

| File | Responsibility |
|------|----------------|
| `setup.ts` | Registers jest-dom matchers, wires the MSW server lifecycle, and polyfills browser APIs jsdom lacks (`matchMedia`, `ResizeObserver`, `URL.createObjectURL`). |
| `factories.ts` | Deterministic builders (`makeUser`, `makeTicket`, `makeTicketDetail`, `makeComment`, `paginate`) with per-test overrides. |
| `handlers.ts` | Default happy-path MSW handlers plus `apiUrl()` and `errorBody()` helpers that mirror `api-contract.md`. |
| `server.ts` | The shared `setupServer` instance. |
| `render.tsx` | `renderWithProviders` — wraps UI in the MUI theme + a routing context, returns a pre-configured `userEvent`, and exposes a location display for navigation assertions. |

Individual tests override a single endpoint with `server.use(...)` to exercise
loading, empty, and failure scenarios without touching the defaults.

## What Each Suite Covers

| Area | File | Highlights |
|------|------|------------|
| Shared UI | `components/ui/*.test.tsx` | `FeedbackAlert` (live region, dismiss), `ConfirmDialog` (open/confirm/cancel), `RequestErrorAlert` (401/404/generic + retry), `EmptyState` |
| Ticket form | `components/tickets/TicketForm.test.tsx` | Rendering, required-field validation, valid submit payload, assignee selection, server field + non-field errors, submitting/disabled state, dirty-cancel confirmation |
| Search & filters | `components/tickets/TicketFilters.test.tsx` | Debounced title search, status/priority/assignee changes, clear-button enablement, CSV export button states |
| Comments | `components/tickets/comments/CommentsSection.test.tsx` | Loading skeleton, empty state, chronological ordering, successful post + reset, required-message validation, load error + retry, failed submit |
| Ticket list page | `pages/TicketListPage.test.tsx` | Row rendering, loading, default vs filtered empty state, error + retry, pagination → URL, export success + rate-limit message |
| Ticket detail page | `pages/TicketDetailPage.test.tsx` | Loading skeleton, full detail + comments, edit hidden for terminal tickets, 404/500 handling + retry, one-time success notice |

Together these cover every dimension in the brief: rendering, user
interactions, form validation, loading / empty / error states, and both
successful and failed API responses.

## Known Trade-offs

- **CSV export** uses an XHR `blob` response type that the MSW/jsdom XHR bridge
  cannot serialise. For the two list-page export assertions only, the
  `exportTicketsCsv` service is mocked with `vi.mock` (partial — every other
  ticket call still flows through MSW). All other network behaviour is exercised
  through the real stack.
- Coverage intentionally concentrates on the components named in the brief. The
  create/edit page wrappers are thin orchestrators over the already-tested
  `TicketForm` and services, so they are not separately covered.

## Extending the Suite

- Add new endpoints to `src/test/handlers.ts` (register more specific paths
  before `:param` catch-alls).
- Prefer a new factory over inline literals when introducing an entity.
- Reach for `server.use(...)` inside a test for the failure/edge case; leave the
  defaults describing the happy path.
