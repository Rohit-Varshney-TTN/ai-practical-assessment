# UI Flow

## Purpose

This document defines the complete user journey, navigation structure, screen behaviour, and interaction patterns for the internal **Support Ticket Management System** React application.

**Audience:** Designers, frontend developers, QA, and product stakeholders.

**Scope:** User experience and navigation only — no React code or component implementation.

**Reference documents:** `requirements-analysis.md`, `acceptance-criteria.md`, `design-notes.md`, `api-contract.md`, `data-model.md`

---

## User Roles

| Role | Description | UI Access |
|------|-------------|-----------|
| **Unauthenticated visitor** | Not logged in | Login page only |
| **Authenticated employee** | Any internal user with valid credentials | Full application access |

### Permission Model (v1)

All authenticated users share equal permissions (DD-02):

- View all tickets
- Create tickets
- Edit non-terminal tickets
- Assign and reassign tickets
- Transition ticket status (per workflow rules)
- Add comments on any ticket
- Search and filter tickets
- Export CSV of tickets they created

There is no admin UI, user management screen, or role-specific navigation in v1.

---

## Application Navigation

### Primary Navigation (Authenticated)

```text
┌─────────────────────────────────────────────────────────────────┐
│  [Logo] Support Tickets     Tickets   + New Ticket    [User ▾]  │
└─────────────────────────────────────────────────────────────────┘
```

| Element | Type | Destination | Visibility |
|---------|------|-------------|------------|
| Logo / App name | Link | `/tickets` | Always |
| Tickets | Nav link | `/tickets` | Always |
| + New Ticket | Button | `/tickets/new` | Always |
| User menu | Dropdown | Logout action | Always |
| Export My Tickets | Menu item or button on list | Triggers CSV download | On ticket list page |

### User Menu

| Item | Action |
|------|--------|
| Display name / email | Read-only; shows logged-in user |
| Log out | Clears session; redirects to `/login` |

### Route Map

| Route | Page | Auth Required |
|-------|------|---------------|
| `/login` | Login | No |
| `/tickets` | Ticket List | Yes |
| `/tickets/new` | Create Ticket | Yes |
| `/tickets/:id` | Ticket Detail | Yes |
| `/tickets/:id/edit` | Edit Ticket | Yes |
| `*` (unknown) | Not Found | — |

### Navigation Rules

- Unauthenticated users accessing any protected route are redirected to `/login`.
- After successful login, redirect to `/tickets` (or originally requested URL if stored).
- After logout, redirect to `/login`; browser back button must not restore authenticated state.
- Active nav item is visually highlighted on `/tickets` and child routes.

---

## Screen Hierarchy

```mermaid
flowchart TD
    subgraph public["Public"]
        Login["Login Page\n/login"]
    end

    subgraph authenticated["Authenticated — AppLayout"]
        List["Ticket List\n/tickets"]
        Create["Create Ticket\n/tickets/new"]
        Detail["Ticket Detail\n/tickets/:id"]
        Edit["Edit Ticket\n/tickets/:id/edit"]
        NotFound["Not Found\n*"]
    end

    Login -->|success| List
    List --> Create
    List --> Detail
    Create -->|success| Detail
    Detail --> Edit
    Edit -->|save / cancel| Detail
    List --> NotFound
```

### Layout Hierarchy

```text
App
├── AuthLayout (login only)
│   └── LoginPage
└── AppLayout (authenticated)
    ├── TopNavigation
    ├── MainContent (outlet)
    │   ├── TicketListPage
    │   ├── CreateTicketPage
    │   ├── TicketDetailPage
    │   └── EditTicketPage
    └── ToastNotifications (global)
```

---

## User Journey

### Journey 1: First Login and Browse

```mermaid
journey
    title First Visit — Browse Tickets
    section Login
      Open application: 3: User
      Enter credentials: 4: User
      Submit login: 4: User
      See ticket list: 5: User
    section Explore
      Scan ticket statuses: 4: User
      Click a ticket: 5: User
      Read details and comments: 5: User
```

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Opens application URL | Login page displayed |
| 2 | Enters email and password | Inline validation on blur |
| 3 | Clicks Sign In | Loading state; API login call |
| 4 | Login succeeds | Redirect to ticket list |
| 5 | Browses paginated list | Tickets displayed with status badges |
| 6 | Clicks a ticket row | Navigates to ticket detail |

---

### Journey 2: Create and Assign a Ticket

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Clicks + New Ticket | Create ticket form displayed |
| 2 | Fills title, description, priority | Client-side validation feedback |
| 3 | Optionally selects assignee | User dropdown populated from API |
| 4 | Clicks Create Ticket | Loading state; POST create |
| 5 | Creation succeeds | Success toast; redirect to detail |
| 6 | Views new ticket | Status shows Open; creator shown |

---

### Journey 3: Resolve a Ticket (Workflow)

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Opens ticket in Open status | Detail page; transition options shown |
| 2 | Clicks Start Progress | Confirmation optional; POST transition |
| 3 | Status becomes In Progress | Badge updates; success toast |
| 4 | Clicks Mark Resolved | POST transition to resolved |
| 5 | Clicks Close Ticket | POST transition to closed |
| 6 | Ticket becomes read-only | Edit controls hidden; comments still allowed |

---

### Journey 4: Search, Filter, and Export

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Types in search box | Debounced search; list refreshes |
| 2 | Selects status filter | Combined filter applied |
| 3 | Reviews filtered results | Pagination updates to match |
| 4 | Clicks Export My Tickets | CSV download of user's created tickets only |
| 5 | Opens CSV in spreadsheet | Correct columns and current values |

---

### Journey 5: Collaborate via Comments

| Step | User Action | System Response |
|------|-------------|-----------------|
| 1 | Opens any ticket (including Closed) | Comments section visible |
| 2 | Types comment in text area | Character count shown |
| 3 | Clicks Add Comment | Loading on button; POST comment |
| 4 | Comment appears in thread | Chronological order; author and timestamp shown |

---

## Page Flow

### Authentication Flow

```mermaid
flowchart LR
    A[Visit protected URL] --> B{Authenticated?}
    B -->|No| C[Redirect to /login]
    C --> D[Submit credentials]
    D --> E{Valid?}
    E -->|No| F[Show error on form]
    F --> D
    E -->|Yes| G[Store tokens]
    G --> H[Redirect to /tickets or return URL]
    B -->|Yes| I[Render requested page]
```

### Ticket Lifecycle Flow (UI)

```mermaid
flowchart TD
    A[Create Ticket] --> B[Open]
    B --> C[In Progress]
    B --> D[Cancelled]
    C --> E[Resolved]
    C --> D
    E --> F[Closed]

    B -.->|edit allowed| G[Edit Ticket]
    C -.->|edit allowed| G
    E -.->|edit allowed| G
    D -.->|read-only| H[Comments only]
    F -.->|read-only| H
```

### Create → Detail → Edit Flow

```mermaid
sequenceDiagram
    participant U as User
    participant List as Ticket List
    participant Create as Create Ticket
    participant Detail as Ticket Detail
    participant Edit as Edit Ticket

    U->>List: Click + New Ticket
    List->>Create: Navigate
    U->>Create: Submit form
    Create->>Detail: Redirect on success
    U->>Detail: Click Edit
    Detail->>Edit: Navigate
    U->>Edit: Save changes
    Edit->>Detail: Redirect on success
```

---

## Pages

### Page: Login

**Route:** `/login`  
**Layout:** `AuthLayout` (centred card, no main navigation)

#### Purpose

Authenticate internal users against pre-seeded accounts. Gate for all application features (BR-01).

#### Components

| Component | Description |
|-----------|-------------|
| App logo / title | Branding and context |
| Login form | Email and password fields |
| Sign In button | Primary submit action |
| Form error alert | Authentication failure message |
| Field error labels | Per-field validation messages |

#### Actions

| Action | Trigger | Result |
|--------|---------|--------|
| Sign In | Submit form | API login; redirect on success |
| Field blur | Tab out of field | Client validation feedback |

#### Expected Behaviour

- Email and password fields are required.
- Submit button disabled while request is in flight.
- Invalid credentials show generic error: *"Invalid email or password."* (no user enumeration).
- Successful login redirects to `/tickets`.
- If session already valid, redirect to `/tickets` immediately.

#### Wireframe Description

```text
┌──────────────────────────────────────┐
│                                      │
│         Support Ticket System        │
│                                      │
│   ┌────────────────────────────┐   │
│   │  Email                       │   │
│   │  [________________________]  │   │
│   │                              │   │
│   │  Password                    │   │
│   │  [________________________]  │   │
│   │                              │   │
│   │  [ Error alert if failed ]   │   │
│   │                              │   │
│   │      [ Sign In ]             │   │
│   └────────────────────────────┘   │
│                                      │
└──────────────────────────────────────┘
```

---

### Page: Ticket List

**Route:** `/tickets`  
**Layout:** `AppLayout`

#### Purpose

Display a paginated, searchable, filterable view of all support tickets. Primary landing page after login (FR-03, FR-08, FR-20–FR-25, FR-29).

#### Components

| Component | Description |
|-----------|-------------|
| Page header | Title: "Tickets" |
| Search input | Text search on ticket title |
| Filter bar | Status, priority, assigned user, created by dropdowns |
| Clear filters button | Resets all search/filter params |
| Export My Tickets button | Triggers CSV download |
| Ticket table / card list | Paginated ticket rows |
| Status badge | Colour-coded workflow state |
| Priority badge | Visual priority indicator |
| Pagination controls | Previous, next, page indicator |
| Empty state panel | Shown when no results |
| Loading skeleton | Shown while fetching |

#### Actions

| Action | Trigger | Result |
|--------|---------|--------|
| Search | Type in search box (debounced 300ms) | URL params update; list refetches |
| Filter | Change any filter dropdown | Combined filter applied |
| Clear filters | Click clear | All params reset; full list shown |
| Sort | Column header click (if enabled) | Ordering param updates |
| Paginate | Click next/previous | Page param updates |
| Row click | Click ticket row | Navigate to `/tickets/:id` |
| + New Ticket | Header button | Navigate to `/tickets/new` |
| Export My Tickets | Button click | CSV download |

#### Expected Behaviour

- Default sort: newest first (`-created_at`).
- Filters persist in URL query parameters (shareable/bookmarkable).
- Table columns: Title, Status, Priority, Assignee, Created By, Created At, Updated At.
- Unassigned tickets show "Unassigned" in assignee column.
- Status and priority displayed as human-readable labels (e.g., "In Progress", not `in_progress`).
- Clicking a row navigates to detail; action buttons do not trigger row navigation.
- Export downloads only tickets created by the logged-in user (BR-09).

#### Wireframe Description

```text
┌────────────────────────────────────────────────────────────────────┐
│ [Logo] Support Tickets    Tickets   [+ New Ticket]    Alice ▾     │
├────────────────────────────────────────────────────────────────────┤
│  Tickets                                                           │
│                                                                    │
│  [ Search tickets...          ]  [Status ▾] [Priority ▾]          │
│  [Assigned to ▾] [Created by ▾]  [Clear]   [Export My Tickets]    │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Title          Status    Priority  Assignee   Created  ...  │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │ VPN not working  Open     High      Bob       Alice   ...   │  │
│  │ Laptop slow      In Prog  Medium    Carol     Dave    ...   │  │
│  │ ...                                                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                    │
│              [ < Previous ]  Page 1 of 4  [ Next > ]               │
└────────────────────────────────────────────────────────────────────┘
```

---

### Page: Create Ticket

**Route:** `/tickets/new`  
**Layout:** `AppLayout`

#### Purpose

Allow authenticated users to submit a new support ticket (FR-01).

#### Components

| Component | Description |
|-----------|-------------|
| Page header | Title: "Create Ticket"; back link to list |
| Title input | Single-line text field |
| Description textarea | Multi-line text field |
| Priority select | Dropdown: Low, Medium, High, Critical (default Medium) |
| Assignee select | Optional user dropdown; includes "Unassigned" |
| Character counters | Title (0/200), description (0/5000) |
| Cancel button | Returns to list without saving |
| Create Ticket button | Primary submit |

#### Actions

| Action | Trigger | Result |
|--------|---------|--------|
| Create Ticket | Submit valid form | POST create; redirect to detail |
| Cancel | Click cancel or back | Navigate to `/tickets` (no save) |
| Select assignee | Dropdown change | Optional assignee set |

#### Expected Behaviour

- Title and description are required.
- Priority defaults to Medium.
- Assignee is optional (unassigned allowed).
- On success: toast *"Ticket created successfully."* and redirect to `/tickets/:id`.
- On validation error: inline field errors from API `details` array.
- Form retains user input on server error (except sensitive fields).

#### Wireframe Description

```text
┌────────────────────────────────────────────────────────────────────┐
│ [Nav bar]                                                          │
├────────────────────────────────────────────────────────────────────┤
│  ← Back to Tickets                                                 │
│  Create Ticket                                                     │
│                                                                    │
│  Title *                                                           │
│  [________________________________________] 0/200                  │
│                                                                    │
│  Description *                                                     │
│  [________________________________________]                        │
│  [________________________________________] 0/5000                 │
│                                                                    │
│  Priority              Assignee                                    │
│  [ Medium          ▾]  [ Unassigned         ▾]                      │
│                                                                    │
│              [ Cancel ]    [ Create Ticket ]                         │
└────────────────────────────────────────────────────────────────────┘
```

---

### Page: Ticket Detail

**Route:** `/tickets/:id`  
**Layout:** `AppLayout`

#### Purpose

Display complete ticket information, workflow controls, and comment thread (FR-04, FR-14, FR-15–FR-19).

#### Components

| Component | Description |
|-----------|-------------|
| Back link | Return to ticket list |
| Ticket header | Title with status and priority badges |
| Metadata panel | Created by, assignee, created at, updated at |
| Description section | Full ticket description text |
| Status transition panel | Buttons for allowed next statuses only |
| Edit button | Navigate to edit page (hidden on terminal tickets) |
| Comments section header | "Comments" with count |
| Comment list | Chronological thread of comments |
| Comment card | Author, timestamp, message per comment |
| Add comment form | Textarea and submit button |
| Terminal state banner | Info banner on closed/cancelled tickets |

#### Actions

| Action | Trigger | Result |
|--------|---------|--------|
| Status transition | Click allowed status button | POST transition; refresh detail |
| Edit | Click Edit button | Navigate to `/tickets/:id/edit` |
| Add comment | Submit comment form | POST comment; append to thread |
| Back | Click back link | Navigate to `/tickets` |

#### Expected Behaviour

- All ticket fields displayed per `Ticket` API schema.
- Status transition panel shows **only** valid next statuses for current state.
- Invalid transitions must not occur via UI; if API returns error, show meaningful message (FR-19).
- Terminal tickets (`closed`, `cancelled`):
  - Show read-only banner: *"This ticket is closed and cannot be edited."* or *"This ticket is cancelled and cannot be edited."*
  - Hide Edit button and status transition buttons.
  - Comments form remains active (DD-07).
- Comments ordered oldest first.
- 404 if ticket does not exist.

#### Status Transition Buttons (by current state)

| Current Status | Buttons Shown |
|----------------|---------------|
| Open | **Start Progress**, **Cancel Ticket** |
| In Progress | **Mark Resolved**, **Cancel Ticket** |
| Resolved | **Close Ticket** |
| Closed | *(none)* |
| Cancelled | *(none)* |

#### Wireframe Description

```text
┌────────────────────────────────────────────────────────────────────┐
│ [Nav bar]                                                          │
├────────────────────────────────────────────────────────────────────┤
│  ← Back to Tickets                                                 │
│                                                                    │
│  VPN access not working          [Open] [High]                     │
│                                                                    │
│  Created by Alice · Assigned to Bob · Created Jul 20 · Updated ... │
│                                                                    │
│  ┌─ Actions ──────────────────────────────────────────────────┐    │
│  │ [Start Progress]  [Cancel Ticket]          [ Edit ]        │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                    │
│  Description                                                       │
│  Cannot connect to corporate VPN since this morning.               │
│                                                                    │
│  ── Comments (2) ─────────────────────────────────────────────   │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Alice · Jul 20, 10:15 AM                                   │    │
│  │ Restarted VPN client, issue persists.                      │    │
│  └────────────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Bob · Jul 20, 11:00 AM                                     │    │
│  │ Checking network logs.                                     │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                    │
│  Add a comment                                                     │
│  [________________________________________] 0/2000                 │
│  [ Add Comment ]                                                   │
└────────────────────────────────────────────────────────────────────┘
```

---

### Page: Edit Ticket

**Route:** `/tickets/:id/edit`  
**Layout:** `AppLayout`

#### Purpose

Update ticket title, description, priority, and assignment on non-terminal tickets (FR-05, FR-06, FR-07).

#### Components

| Component | Description |
|-----------|-------------|
| Page header | Title: "Edit Ticket"; back link to detail |
| Title input | Pre-filled |
| Description textarea | Pre-filled |
| Priority select | Pre-filled |
| Assignee select | Pre-filled; includes Unassigned |
| Character counters | Title and description |
| Cancel button | Return to detail without saving |
| Save Changes button | Primary submit |

#### Actions

| Action | Trigger | Result |
|--------|---------|--------|
| Save Changes | Submit valid form | PATCH update; redirect to detail |
| Cancel | Click cancel | Navigate to detail without saving |
| Unassign | Select "Unassigned" | Sets assignee to null on save |

#### Expected Behaviour

- Form pre-populated with current ticket values.
- Status is **not** editable on this page — use detail page transition controls.
- Accessing edit URL for `closed` or `cancelled` ticket shows error state and blocks form (DD-06).
- On success: toast *"Ticket updated successfully."* and redirect to detail.
- `created_by` and `created_at` are displayed read-only in a sidebar or footer note if shown.

#### Wireframe Description

```text
┌────────────────────────────────────────────────────────────────────┐
│ [Nav bar]                                                          │
├────────────────────────────────────────────────────────────────────┤
│  ← Back to Ticket                                                  │
│  Edit Ticket                                                       │
│                                                                    │
│  Title *                                                           │
│  [VPN access not working____________] 22/200                         │
│                                                                    │
│  Description *                                                     │
│  [Cannot connect to corporate VPN...]  120/5000                    │
│                                                                    │
│  Priority              Assignee                                    │
│  [ High            ▾]  [ Bob Smith          ▾]                      │
│                                                                    │
│              [ Cancel ]    [ Save Changes ]                        │
└────────────────────────────────────────────────────────────────────┘
```

---

### Page: Not Found

**Route:** `*` (catch-all)

#### Purpose

Inform the user that the requested route or resource does not exist.

#### Components

| Component | Description |
|-----------|-------------|
| 404 message | "Page not found" |
| Back to Tickets link | Navigate to list |

#### Actions

| Action | Trigger | Result |
|--------|---------|--------|
| Back to Tickets | Link click | Navigate to `/tickets` |

#### Expected Behaviour

- Displayed for unknown routes.
- Ticket detail with invalid UUID shows API 404 error state (see Error States).

---

## Form Behaviour

### General Form Rules

| Rule | Application |
|------|-------------|
| Validate on submit | All forms validate before API call |
| Validate on blur | Individual fields validated after first blur |
| Disable submit while loading | Prevent duplicate submissions |
| Preserve input on error | Retain field values after server validation failure |
| Required indicator | Asterisk (*) on required field labels |
| Focus management | Focus first invalid field on validation failure |
| Keyboard submit | Enter submits single-line forms; Ctrl+Enter submits comment textarea |

### Form-Specific Behaviour

| Form | Submit Action | Redirect on Success |
|------|---------------|---------------------|
| Login | POST `/api/v1/auth/login/` | `/tickets` |
| Create Ticket | POST `/api/v1/tickets/` | `/tickets/:id` |
| Edit Ticket | PATCH `/api/v1/tickets/:id/` | `/tickets/:id` |
| Add Comment | POST `/api/v1/tickets/:id/comments/` | Stay on detail (refresh thread) |
| Status Transition | POST `/api/v1/tickets/:id/transition/` | Stay on detail (refresh) |

### Assignee Dropdown

- Populated from `GET /api/v1/users/`.
- Searchable/typeahead if user list exceeds 10 entries.
- First option: "Unassigned" (maps to `null`).
- Displays: `First Last (email)`.

---

## Validation Behaviour

### Client-Side Validation (Before API Call)

| Field | Rules | Error Message Example |
|-------|-------|----------------------|
| Email (login) | Required; valid email format | "Enter a valid email address." |
| Password (login) | Required | "Password is required." |
| Title | Required; 1–200 chars | "Title is required." / "Title must be 200 characters or fewer." |
| Description | Required; 1–5000 chars | "Description is required." |
| Priority | Must be valid enum | "Select a valid priority." |
| Comment message | Required; 1–2000 chars | "Comment cannot be empty." |

### Server-Side Validation (API Error Display)

| Source | UI Behaviour |
|--------|--------------|
| `error.details[].field` | Inline error below matching form field |
| `error.message` | Toast or form-level alert banner |
| `INVALID_STATUS_TRANSITION` | Alert near status buttons with allowed transitions |
| `TICKET_NOT_EDITABLE` | Full-page or inline message on edit attempt |

### Workflow Validation (Status Transitions)

- Only allowed transition buttons are rendered (proactive guard — OQ-15).
- If API rejects transition, display server message verbatim from `error.details`.
- Example: *"Allowed transitions from open: in_progress, cancelled."*
- Ticket state does not update in UI until API confirms success.

---

## Loading States

| Context | Loading Indicator | User Interaction |
|---------|-------------------|------------------|
| Login submit | Button spinner + "Signing in…" | Form disabled |
| Ticket list initial load | Skeleton rows (5–8 placeholders) | Page not interactive |
| Ticket list filter/search | Subtle overlay or row skeleton | Filters remain usable |
| Ticket detail load | Skeleton layout matching detail structure | — |
| Create / edit submit | Button spinner + "Saving…" | Form disabled |
| Status transition | Button spinner on clicked button | Other actions disabled briefly |
| Add comment | Button spinner + "Posting…" | Textarea disabled |
| Export CSV | Button spinner + "Exporting…" | Button disabled |
| User dropdown load | Select shows "Loading users…" | Dropdown disabled until ready |

### Loading Duration

- Show loading indicator if request exceeds **200ms**.
- Show slow-request message if request exceeds **5 seconds**: *"This is taking longer than expected…"*

---

## Empty States

| Context | Condition | Message | Action |
|---------|-----------|---------|--------|
| Ticket list | No tickets in system | "No tickets yet. Create the first support ticket." | Button: Create Ticket |
| Ticket list | Filters match nothing | "No tickets match your search or filters." | Link: Clear filters |
| Comments | No comments on ticket | "No comments yet. Be the first to add one." | Focus comment textarea |
| Assignee dropdown | Only unassigned option | Dropdown still functional | — |
| CSV export | User has zero created tickets | File downloads with headers only; toast: *"Export complete. No tickets to export."* | — |

### Empty State Visual Pattern

```text
┌────────────────────────────────────┐
│           [ illustration ]         │
│                                    │
│        No tickets found            │
│   Try adjusting your filters       │
│                                    │
│         [ Clear Filters ]          │
└────────────────────────────────────┘
```

---

## Error States

| Context | Condition | UI Treatment |
|---------|-----------|--------------|
| Login | Invalid credentials | Form alert: "Invalid email or password." |
| Login | Network error | Form alert: "Unable to connect. Check your network and try again." |
| Ticket list | API failure | Full-page error with retry button |
| Ticket detail | 404 Not Found | "Ticket not found." with link to list |
| Ticket detail | API failure | Error banner with retry |
| Edit ticket | Terminal state | "This ticket cannot be edited." with link back to detail |
| Status transition | Invalid transition | Inline alert at transition panel (FR-19) |
| Create / edit form | Validation error | Inline field errors + summary if multiple |
| Add comment | Empty message | Inline field error |
| Export | API failure | Toast: "Export failed. Please try again." |
| Export | Rate limited (429) | Toast: "Too many export requests. Try again later." |
| Session expired | 401 on any request | Toast: "Session expired." → redirect to login |
| Global | Unhandled error | Toast: "Something went wrong. Please try again." |

### Error Boundary

- React error boundary wraps route segments.
- Renders fallback: *"Something went wrong."* with reload button.
- Does not catch API errors (handled inline).

---

## Success Messages

| Action | Message Type | Message Text |
|--------|--------------|--------------|
| Login | — (redirect only) | No toast; redirect is sufficient |
| Create ticket | Toast (success) | "Ticket created successfully." |
| Update ticket | Toast (success) | "Ticket updated successfully." |
| Status transition | Toast (success) | "Status updated to [label]." |
| Add comment | Toast (success) | "Comment added." |
| Export CSV | Toast (success) | "Export complete." or "Export complete. No tickets to export." |
| Clear filters | — | No toast; list refresh is sufficient |

### Toast Behaviour

- Auto-dismiss after **4 seconds**.
- Dismissible via close button.
- Position: top-right (desktop); top-center (mobile).
- Maximum one toast visible at a time; queue if needed.

---

## Confirmation Dialogs

| Action | Confirmation Required | Dialog Content |
|--------|----------------------|----------------|
| Cancel ticket | **Yes** | "Are you sure you want to cancel this ticket? This action cannot be undone." [Go Back] [Cancel Ticket] |
| Close ticket | **Yes** | "Mark this ticket as closed? It will become read-only." [Go Back] [Close Ticket] |
| Log out | **Yes** | "Are you sure you want to log out?" [Stay] [Log Out] |
| Create ticket | No | — |
| Edit ticket | No | — |
| Start Progress | No | Immediate transition |
| Mark Resolved | No | Immediate transition |
| Add comment | No | — |
| Export CSV | No | — |
| Navigate away with unsaved form | **Yes** (if dirty) | "You have unsaved changes. Leave without saving?" [Stay] [Leave] |

### Destructive Actions

- Cancel Ticket and Close Ticket buttons use warning/destructive styling.
- Confirm button on destructive dialogs uses danger colour.

---

## Search Experience

### Search Input

| Aspect | Behaviour |
|--------|-----------|
| Location | Top of ticket list page |
| Placeholder | "Search by title…" |
| Debounce | 300ms after last keystroke |
| Min characters | No minimum; empty clears search |
| URL sync | `?search=keyword` |
| Case | Case-insensitive (matches API) |
| Special characters | Accepted; no client-side stripping |

### Filter Controls

| Filter | Control Type | URL Param |
|--------|------------|-----------|
| Status | Single-select dropdown | `status` |
| Priority | Single-select dropdown | `priority` |
| Assigned to | Searchable user dropdown | `assigned_user` |
| Created by | Searchable user dropdown | `created_by` |

### Combined Search + Filter UX

```mermaid
flowchart LR
    A[User types / selects] --> B[Update URL params]
    B --> C[Debounced API call]
    C --> D{Results?}
    D -->|Yes| E[Render ticket rows]
    D -->|No| F[Show empty state]
    G[Clear filters] --> B
```

- Active filters shown as removable chips below the filter bar (optional enhancement).
- "Clear all" resets `search`, `status`, `priority`, `assigned_user`, `created_by` params.
- Pagination resets to page 1 when search or filter changes.

---

## CSV Export Flow

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Ticket List
    participant API as GET /tickets/export/

    U->>UI: Click Export My Tickets
    UI->>UI: Show loading on button
    UI->>API: Request with Bearer token
    alt Has created tickets
        API-->>UI: 200 text/csv (rows)
        UI->>U: Browser download my-tickets-YYYY-MM-DD.csv
        UI->>U: Toast Export complete.
    else No created tickets
        API-->>UI: 200 text/csv (headers only)
        UI->>U: Browser download
        UI->>U: Toast Export complete. No tickets to export.
    else Error
        API-->>UI: 401 / 429 / 500
        UI->>U: Toast error message
    end
```

### Export UX Rules

| Rule | Detail |
|------|--------|
| Scope | Only tickets created by logged-in user (BR-09) |
| Location | Button on ticket list page header area |
| Filters ignored | Export is not affected by active list filters |
| Filename | `my-tickets-YYYY-MM-DD.csv` |
| No preview | Direct download; no modal |
| Rate limit | Show friendly message on 429 |

---

## Responsive Behaviour

### Breakpoints

| Name | Width | Layout |
|------|-------|--------|
| Mobile | < 640px | Single column; stacked filters |
| Tablet | 640px – 1024px | Condensed table; filters wrap |
| Desktop | > 1024px | Full table; horizontal filter bar |

### Mobile Adaptations

| Element | Desktop | Mobile |
|---------|---------|--------|
| Navigation | Horizontal nav bar | Hamburger menu with slide-out drawer |
| Ticket list | Table | Card list (stacked) |
| Filters | Single row | Stacked vertically; collapsible "Filters" panel |
| Ticket detail | Two-column metadata + content | Single column stacked |
| Status buttons | Inline row | Full-width stacked buttons |
| Pagination | Previous / Page X of Y / Next | Simplified: Previous · Next only |
| Create / edit forms | Standard width (max 640px centred) | Full width with padding |

### Touch Targets

- Minimum interactive element size: **44 × 44 px**.
- Adequate spacing between action buttons on mobile.

### Accessibility (Responsive)

- All interactive elements keyboard accessible.
- Focus order follows visual layout.
- Status badges include text labels (not colour alone).
- Form fields have associated `<label>` elements.
- Error messages linked via `aria-describedby`.

---

## Status and Priority Display

### Status Badge Colours (Suggested)

| Status | Label | Colour Intent |
|--------|-------|---------------|
| `open` | Open | Blue |
| `in_progress` | In Progress | Amber |
| `resolved` | Resolved | Green |
| `closed` | Closed | Gray |
| `cancelled` | Cancelled | Red |

### Priority Badge Colours (Suggested)

| Priority | Label | Colour Intent |
|----------|-------|---------------|
| `low` | Low | Gray |
| `medium` | Medium | Blue |
| `high` | High | Orange |
| `critical` | Critical | Red |

---

## Accessibility Considerations

| Requirement | Implementation |
|-------------|----------------|
| Keyboard navigation | All actions reachable via Tab and Enter/Space |
| Screen readers | Semantic HTML; `aria-live` for toasts and async updates |
| Focus management | Focus moved to main content on route change |
| Colour contrast | WCAG AA minimum for text and badges |
| Form labels | Every input has visible label |
| Error announcements | `aria-live="polite"` on validation summary |
| Skip link | "Skip to main content" link at page top |

---

## Requirement Traceability

| Requirement | UI Element |
|-------------|------------|
| FR-01 | Create Ticket page |
| FR-03, FR-29 | Ticket List with pagination |
| FR-04, FR-14 | Ticket Detail with comments |
| FR-05–FR-07 | Edit Ticket page |
| FR-08, FR-20–FR-25 | Search and filter bar on list |
| FR-09, FR-26–FR-28 | Export My Tickets button |
| FR-15–FR-19 | Status transition panel on detail |
| FR-10–FR-13 | Add comment form on detail |
| BR-01 | Login gate; protected routes |
| BR-09 | Export scoped to creator (server-enforced) |
| BR-10 | No user management screens |

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| `api-contract.md` | API actions map to UI interactions |
| `design-notes.md` | Frontend architecture and design decisions |
| `acceptance-criteria.md` | QA scenarios validate these flows |
| `implementation-plan.md` | M-11, M-12, M-13, M-14 implement these screens |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-07-20 | Development Team | Initial UI flow specification |

---

*Document status: Approved for implementation (M-11, M-12, M-13).*
