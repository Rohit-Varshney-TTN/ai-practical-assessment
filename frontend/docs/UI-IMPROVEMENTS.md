# UI Improvements

This document summarizes the frontend UX consistency pass applied across all pages. **No business logic or API behavior was changed** — only presentation, shared components, and user feedback patterns.

## Shared components introduced

| Component | Location | Purpose |
|-----------|----------|---------|
| `ContentCard` | `components/common/ContentCard.tsx` | Standard bordered surface with consistent padding (`xs: 2.5`, `md: 3`) |
| `PageStack` | `components/common/PageStack.tsx` | Uniform vertical page rhythm (`spacing={3}`) |
| `BackButton` | `components/common/BackButton.tsx` | Consistent back navigation with icon |
| `SectionHeading` | `components/common/SectionHeading.tsx` | Semantic `h2` section titles |
| `ResponsiveMetadataGrid` | `components/common/ResponsiveMetadataGrid.tsx` | 1 → 2 → 3 column metadata layout |
| `EmptyState` | `components/ui/EmptyState.tsx` | Reusable empty-state title + description |
| `FeedbackAlert` | `components/ui/FeedbackAlert.tsx` | Dismissible success/error/info with `aria-live` |
| `ConfirmDialog` | `components/ui/ConfirmDialog.tsx` | Accessible confirmation modal |
| `TicketLoadErrorAlert` | `components/tickets/TicketLoadErrorAlert.tsx` | Shared ticket 404/load error messaging |
| `TicketFormSkeleton` | `components/tickets/TicketFormSkeleton.tsx` | Form-shaped loading placeholder |

## Utilities & hooks

| Name | Location | Purpose |
|------|----------|---------|
| `toApiError` | `utils/apiError.ts` | Normalize caught errors to `ApiError` |
| `usePageNotice` | `hooks/usePageNotice.ts` | Read/clear one-time success notices via router state |

## Page-by-page changes

### Home (`/`)
- Added `PageHeader` with primary CTA to ticket list
- Replaced dev-oriented API URL display with user-facing feature summary
- Uses `Stack` spacing consistent with other pages

### Not found (`*`)
- Uses `PlaceholderPanel` for visual consistency
- Descriptive `h1` ("Page not found") instead of "404"
- Links to both home and ticket list

### Ticket list (`/tickets`)
- Export feedback uses `FeedbackAlert` (live region) instead of raw `Alert`
- Table region has `aria-busy` and `aria-live` during loading
- Filter bar uses `ContentCard`

### Ticket detail (`/tickets/:id`)
- `PageStack` + `BackButton` layout
- Success notice after create/edit via `usePageNotice` + `FeedbackAlert`
- Shared `TicketLoadErrorAlert` for errors
- Loading skeleton uses `ContentCard` and `aria-busy`

### Ticket create (`/tickets/new`)
- `TicketFormSkeleton` while assignee list loads
- Cancel on dirty form shows `ConfirmDialog`
- Success redirects with router state notice on detail page
- `toApiError` for submit errors

### Ticket edit (`/tickets/:id/edit`)
- Uses `TicketFormSkeleton` instead of full detail skeleton
- Shared load error component and terminal-status warning with human-readable status
- Same dirty-cancel confirmation and success notice pattern as create

### Comments (detail page section)
- `ContentCard` + `SectionHeading`
- `EmptyState` for no comments
- Success `FeedbackAlert` after posting a comment
- `aria-busy` on section while loading

## Consistency matrix

| Pattern | Implementation |
|---------|----------------|
| **Loading** | Route `LoadingFallback`, table skeleton rows, `TicketDetailSkeleton`, `TicketFormSkeleton`, comment skeletons, submit button text |
| **Empty** | `TableEmptyState`, `EmptyState`, filter-aware list message |
| **Errors** | `RequestErrorAlert` with retry, form field errors, `TicketLoadErrorAlert`, list-specific auth message |
| **Success** | `FeedbackAlert` on list export, comment post, and post-create/edit redirect |
| **Confirmations** | `ConfirmDialog` when leaving a dirty ticket form |
| **Responsive** | Existing breakpoints preserved; shared grid and form action stacks |
| **Accessibility** | Skip link, `#main-content`, `role="alert"` on errors, `aria-live` on feedback, `aria-busy` on loading regions, dialog ARIA labels |
| **MUI** | `ContentCard` replaces repeated `Paper variant="outlined"` padding |

## Intentionally unchanged

- API calls, validation rules, routing paths, and filter/export behavior
- `StatusHistoryPlaceholder` remains a stub (future milestone)
- No global toast/Snackbar provider (inline `FeedbackAlert` keeps scope minimal)
- Authentication flows not yet implemented
