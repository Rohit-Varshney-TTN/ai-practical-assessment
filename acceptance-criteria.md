# Acceptance Criteria

## Purpose

This document defines testable acceptance conditions for the internal Support Ticket Management System. It translates functional requirements from `requirements-analysis.md` into verifiable criteria for developers, QA, and stakeholders. Criteria are written in behavioral terms and do not prescribe implementation.

## Scope

This document covers:

- All functional requirements **FR-01 through FR-30**
- Related business rules **BR-01 through BR-11**
- Documented edge cases **EC-01 through EC-17**
- Non-functional acceptance conditions derived from **NFR-01 through NFR-24**
- Definition of Done, QA test scenarios, and a final acceptance checklist

**Out of scope for this document:** architecture, API specifications, database schema, and implementation design.

## Reference Documents

| Document | Relationship |
|----------|--------------|
| `requirements-analysis.md` | Source of functional and non-functional requirements |
| `test-strategy.md` | Overall testing approach |

## Assumptions Applied

The following assumptions from `requirements-analysis.md` are used to make criteria testable. If stakeholders amend these, corresponding criteria must be updated.

| ID | Assumption Used in Criteria |
|----|-------------------------------|
| A-02 | New tickets are created with status **Open** |
| A-03 | Priority is a discrete enumerated value (e.g., Low, Medium, High) |
| A-04 | All authenticated internal users share the same functional permissions |
| A-05 | Ticket list visibility follows the approved visibility rule (see § Global Preconditions) |
| A-07 | Title search supports partial matching (contains) |
| A-08 | Multiple filters may be combined in a single query |
| A-12 | Editing ticket information includes title, description, priority, assignment, and status (where transition is valid) |

### Global Preconditions

- A valid authenticated internal user session exists before any acceptance scenario runs (BR-01).
- Pre-populated user records exist in the system (BR-10, D-01).
- User management (create, update, delete users) is not available and must not appear as a feature (BR-10).

### Pending Stakeholder Decisions

Criteria marked with **[PENDING]** depend on open questions in `requirements-analysis.md`. Until resolved, validation uses the assumptions above. QA must re-verify affected criteria after decisions are recorded.

---

## Global Validation Rules

These rules apply across all features unless a specific requirement states otherwise.

### Ticket Field Validation

| Field | Rule | Error Condition |
|-------|------|-----------------|
| Title | Required on create; non-empty after trim | Missing or blank title rejected |
| Description | Required on create; non-empty after trim | Missing or blank description rejected |
| Priority | Required; must be a valid predefined value | Invalid or missing priority rejected |
| Status | Must be a valid workflow state; transitions must follow allowed matrix | Invalid state or transition rejected |
| Assigned User | Optional; if provided, must reference an existing user | Non-existent user reference rejected |
| Created By | System-set at creation; not user-editable | User attempt to set or change rejected |
| Created At | System-set at creation; not user-editable | User attempt to set or change rejected |
| Updated At | System-maintained on each modification | Reflects time of last successful change |

### Comment Field Validation

| Field | Rule | Error Condition |
|-------|------|-----------------|
| Ticket | Required; must reference an existing ticket | Missing, invalid, or non-existent ticket rejected |
| Message | Required; non-empty after trim | Blank comment rejected |
| Created By | System-set from authenticated user | User attempt to impersonate another author rejected |
| Created At | System-set at creation | User attempt to set or change rejected |

### Search and Filter Validation

| Input | Rule | Error Condition |
|-------|------|-----------------|
| Status filter | If provided, must be a valid status value | Invalid status rejected |
| Priority filter | If provided, must be a valid priority value | Invalid priority rejected |
| Assigned User filter | If provided, must reference an existing user | Invalid user reference rejected |
| Created User filter | If provided, must reference an existing user | Invalid user reference rejected |
| Title search | Input sanitized; safe query behavior | Malformed input handled without system failure |

### Export Validation

| Rule | Error Condition |
|------|-----------------|
| User must be authenticated | Unauthenticated export rejected |
| Export scope limited to tickets where authenticated user is Created By | Tickets created by other users excluded |

### General Validation Behavior

- All user input is validated on the server regardless of client-side validation (NFR-17).
- Validation failures return clear, consistent, user-comprehensible error messages (NFR-18).
- Invalid workflow transitions return a specific error identifying the disallowed transition (FR-18, FR-19).

---

## Workflow Transition Matrix

The system must enforce exactly these allowed transitions. All others are rejected (BR-05, BR-06, FR-16, FR-17).

| Current Status | Allowed Target Status |
|----------------|----------------------|
| Open | In Progress, Cancelled |
| In Progress | Resolved, Cancelled |
| Resolved | Closed |
| Closed | *(none — terminal)* |
| Cancelled | *(none — terminal)* |

---

## Functional Requirement Acceptance Criteria

### FR-01: Create Support Ticket

**Requirement:** The system shall allow an authenticated user to create a support ticket with a title and description.

#### Acceptance Criteria

- [ ] AC-01.1: An authenticated user can create a ticket by providing a title and description.
- [ ] AC-01.2: Newly created ticket is assigned status **Open** (A-02).
- [ ] AC-01.3: Created By is set to the authenticated user automatically.
- [ ] AC-01.4: Created At and Updated At are set automatically at creation.
- [ ] AC-01.5: User receives confirmation that the ticket was created successfully.

#### Validation Rules

- Title and description are required and non-empty (BR-02).
- Priority must be valid if required at creation **[PENDING: default priority — OQ-01]**.
- Assigned User is optional at creation (EC-06).

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-01.1 | User submits valid title and description | Ticket created with status Open; user shown as Created By |
| S-01.2 | User creates ticket without assigning a user | Ticket created successfully with no assignee |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-01.1 | Unauthenticated user attempts to create a ticket | Request rejected; user prompted to authenticate |
| F-01.2 | User submits ticket without title | Validation error; ticket not created |
| F-01.3 | User submits ticket without description | Validation error; ticket not created |
| F-01.4 | User submits blank or whitespace-only title or description | Validation error; ticket not created |

---

### FR-02: Record Ticket Fields

**Requirement:** The system shall record priority, status, assigned user, created by, created at, and updated at on each ticket.

#### Acceptance Criteria

- [ ] AC-02.1: Every ticket displays or returns all required fields: Title, Description, Priority, Status, Assigned User, Created By, Created At, Updated At.
- [ ] AC-02.2: Created By and Created At are immutable after creation (BR-03).
- [ ] AC-02.3: Updated At changes when any editable ticket field is successfully modified (BR-04).
- [ ] AC-02.4: Assigned User may be empty if no assignment has been made.

#### Validation Rules

- Priority must be a valid enumerated value (A-03).
- Status must be one of: Open, In Progress, Resolved, Closed, Cancelled.
- Assigned User, if present, must reference an existing user (BR-11).

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-02.1 | View a newly created ticket | All fields present; Created By and Created At populated |
| S-02.2 | Edit ticket title | Updated At reflects modification time |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-02.1 | Attempt to modify Created By via edit | Change rejected |
| F-02.2 | Attempt to modify Created At via edit | Change rejected |
| F-02.3 | Set priority to an undefined value | Validation error |

---

### FR-03: Paginated Ticket List

**Requirement:** The system shall display a paginated list of tickets to authenticated users.

#### Acceptance Criteria

- [ ] AC-03.1: Authenticated users can access a ticket list view.
- [ ] AC-03.2: List results are paginated; a single request does not return the entire ticket dataset (FR-29, P-01).
- [ ] AC-03.3: User can navigate between pages (next, previous, or equivalent).
- [ ] AC-03.4: List displays key ticket attributes sufficient to identify and select a ticket (at minimum: title, status, priority, assignee, creator).
- [ ] AC-03.5: List respects approved ticket visibility rules **[PENDING — OQ-02]**.

#### Validation Rules

- Page number and page size parameters, if accepted, must be valid positive integers.
- Page size must not exceed approved maximum **[PENDING — OQ-09]**.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-03.1 | User opens ticket list with more tickets than page size | First page displayed with navigation to additional pages |
| S-03.2 | User navigates to page 2 | Correct subset of tickets displayed |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-03.1 | Unauthenticated user accesses ticket list | Access denied; user prompted to authenticate |
| F-03.2 | User requests page beyond last page | Empty results page returned; no system error (EC-14) |

---

### FR-04: View Ticket Details

**Requirement:** The system shall allow a user to view complete details of a ticket.

#### Acceptance Criteria

- [ ] AC-04.1: User can open a ticket and view all ticket fields (FR-02).
- [ ] AC-04.2: Ticket detail includes associated comments (FR-14).
- [ ] AC-04.3: Detail view reflects the current state of the ticket at time of viewing.
- [ ] AC-04.4: User can only view tickets permitted by visibility rules **[PENDING — OQ-02]**.

#### Validation Rules

- Ticket identifier must reference an existing ticket.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-04.1 | User selects a ticket from the list | Full ticket detail displayed with all fields and comments |
| S-04.2 | Ticket has multiple comments | All comments displayed in chronological order |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-04.1 | User requests detail for non-existent ticket | Not found error with clear message |
| F-04.2 | Unauthenticated user requests ticket detail | Access denied |
| F-04.3 | User requests ticket they are not permitted to view **[PENDING — OQ-02]** | Access denied |

---

### FR-05: Edit Ticket Information

**Requirement:** The system shall allow authorized users to edit ticket information.

#### Acceptance Criteria

- [ ] AC-05.1: Authorized user can edit editable ticket fields: title, description, priority, assignment, and status where transition is valid (A-12).
- [ ] AC-05.2: Created By and Created At cannot be edited (BR-03).
- [ ] AC-05.3: Updated At is refreshed after a successful edit (BR-04).
- [ ] AC-05.4: Edit permissions follow approved authorization rules **[PENDING — OQ-03]**.
- [ ] AC-05.5: Editing is restricted or permitted on terminal-state tickets per approved rules **[PENDING — OQ-05; assumed: Closed and Cancelled tickets are not editable — EC-09]**.

#### Validation Rules

- Title and description must remain non-empty if edited.
- Status changes must follow workflow transition matrix.
- Assigned User must reference an existing user if provided.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-05.1 | Authorized user updates ticket title and description | Changes saved; Updated At refreshed |
| S-05.2 | Authorized user updates priority on an Open ticket | Priority updated successfully |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-05.1 | Unauthorized user attempts edit **[PENDING — OQ-03]** | Access denied |
| F-05.2 | User clears title or description | Validation error; change not saved |
| F-05.3 | User attempts to edit Closed ticket **[PENDING — OQ-05]** | Edit rejected per terminal-state rules |
| F-05.4 | User attempts to edit Created By | Change rejected |

---

### FR-06: Assign or Reassign Ticket

**Requirement:** The system shall allow a ticket to be assigned or reassigned to a user.

#### Acceptance Criteria

- [ ] AC-06.1: Authorized user can assign an unassigned ticket to a valid user.
- [ ] AC-06.2: Authorized user can reassign a ticket from one user to another.
- [ ] AC-06.3: User can assign a ticket to themselves (EC-08).
- [ ] AC-06.4: Assignment updates Updated At.
- [ ] AC-06.5: Assignee is visible on ticket list and detail views.
- [ ] AC-06.6: Assignment permissions follow approved authorization rules **[PENDING — OQ-03]**.

#### Validation Rules

- Assigned User must reference an existing pre-populated user (BR-11).
- Non-existent user assignment rejected (EC-07).

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-06.1 | User assigns Open ticket to a valid team member | Assigned User updated; visible on detail and list |
| S-06.2 | User reassigns ticket from User A to User B | Assignment updated to User B |
| S-06.3 | User assigns ticket to themselves | Assignment succeeds |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-06.1 | User assigns ticket to non-existent user | Validation error; assignment not saved (EC-07) |
| F-06.2 | Unauthorized user attempts assignment **[PENDING — OQ-03]** | Access denied |

---

### FR-07: Update Ticket Priority

**Requirement:** The system shall allow ticket priority to be updated.

#### Acceptance Criteria

- [ ] AC-07.1: Authorized user can change ticket priority to any valid priority value.
- [ ] AC-07.2: Priority change updates Updated At.
- [ ] AC-07.3: Updated priority is visible on list and detail views.
- [ ] AC-07.4: Priority update permissions follow approved authorization rules **[PENDING — OQ-03]**.

#### Validation Rules

- Priority must be a valid predefined enumerated value (A-03).

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-07.1 | User changes priority from Medium to High | Priority updated and displayed |
| S-07.2 | User changes priority on In Progress ticket | Priority updated successfully |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-07.1 | User sets invalid priority value | Validation error |
| F-07.2 | Unauthorized user attempts priority change **[PENDING — OQ-03]** | Access denied |

---

### FR-08: Search and Filter Tickets

**Requirement:** The system shall support searching and filtering tickets (see FR-20 through FR-25).

#### Acceptance Criteria

- [ ] AC-08.1: User can search and/or filter the ticket list without loading all tickets outside pagination.
- [ ] AC-08.2: Results reflect active search and filter criteria.
- [ ] AC-08.3: Clearing search/filter restores default list view.
- [ ] AC-08.4: Combined criteria are supported when multiple filters are applied (FR-25, A-08).

*Detailed criteria for individual search dimensions are defined in FR-20 through FR-25.*

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-08.1 | User applies status filter only | Only tickets matching status shown |
| S-08.2 | User applies multiple filters | Results match all active criteria |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-08.1 | User applies filter yielding zero results | Empty state displayed; not an error (EC-10) |
| F-08.2 | User provides invalid filter value | Validation error with clear message |

---

### FR-09: Export Own Tickets to CSV

**Requirement:** The system shall allow a user to export to CSV only the tickets they created.

*See also FR-26 through FR-28 for detailed export criteria.*

#### Acceptance Criteria

- [ ] AC-09.1: Authenticated user can initiate CSV export of their created tickets.
- [ ] AC-09.2: Export contains only tickets where the user is Created By (BR-09, FR-27).
- [ ] AC-09.3: Tickets created by other users are never included, including tickets assigned to the user.
- [ ] AC-09.4: Export is enforced server-side, not only in the user interface (S-04).
- [ ] AC-09.5: Exported values reflect current ticket data at time of export (FR-28).

#### Validation Rules

- User must be authenticated.
- Export scope is strictly limited to creator's tickets.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-09.1 | User exports CSV; user created 5 tickets | CSV contains exactly those 5 tickets |
| S-09.2 | User is assignee but not creator of a ticket | That ticket is excluded from export |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-09.1 | Unauthenticated user attempts export | Access denied |
| F-09.2 | User attempts to export another user's tickets via manipulated request | Only own tickets exported; manipulation ineffective |
| F-09.3 | User has created zero tickets | Empty export or clear message **[PENDING — OQ-11]** |

---

### FR-10: Add Comments to Tickets

**Requirement:** The system shall allow authenticated users to add comments to any ticket.

#### Acceptance Criteria

- [ ] AC-10.1: Authenticated user can add a comment to an existing ticket.
- [ ] AC-10.2: Comment is persisted and associated with the ticket.
- [ ] AC-10.3: Created By on the comment is set to the authenticated user.
- [ ] AC-10.4: Created At on the comment is set automatically.
- [ ] AC-10.5: Comments on Closed or Cancelled tickets follow approved rules **[PENDING — OQ-06; assumed: allowed — EC-05]**.

#### Validation Rules

- Message is required and non-empty (EC-13).
- Ticket must exist (BR-07).

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-10.1 | User submits valid comment on Open ticket | Comment saved and visible on ticket detail |
| S-10.2 | Multiple users comment on same ticket | All comments visible; each shows correct author |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-10.1 | Unauthenticated user adds comment | Access denied |
| F-10.2 | User submits empty comment | Validation error (EC-13) |
| F-10.3 | User comments on non-existent ticket | Not found or validation error |

---

### FR-11: Comment Associated with One Ticket

**Requirement:** Each comment shall be associated with exactly one ticket.

#### Acceptance Criteria

- [ ] AC-11.1: Every comment is linked to exactly one parent ticket.
- [ ] AC-11.2: A comment cannot be linked to multiple tickets.
- [ ] AC-11.3: Comment detail or list view identifies the parent ticket.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-11.1 | User views a comment | Parent ticket is identifiable |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-11.1 | Attempt to associate comment with multiple tickets | Rejected; not supported |

---

### FR-12: Comment Records Required Fields

**Requirement:** Each comment shall record the message, created by, and created at.

#### Acceptance Criteria

- [ ] AC-12.1: Every comment stores message, created by, and created at.
- [ ] AC-12.2: Created By and Created At are system-set and accurate.
- [ ] AC-12.3: All three fields are visible on ticket detail.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-12.1 | User creates comment | Message, author, and timestamp displayed |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-12.1 | Comment created without message | Rejected (EC-13) |

---

### FR-13: Comments Cannot Exist Without Ticket

**Requirement:** Comments shall not exist without a parent ticket.

#### Acceptance Criteria

- [ ] AC-13.1: A comment cannot be created without a valid ticket reference (BR-08).
- [ ] AC-13.2: Orphan comments do not exist in the system.
- [ ] AC-13.3: Deleting or removing a ticket handles comments per approved data rules **[PENDING — ticket deletion not in scope; comments always require existing parent]**.

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-13.1 | Create comment without ticket reference | Validation error; comment not created |
| F-13.2 | Create comment referencing non-existent ticket | Validation error; comment not created |

---

### FR-14: Display Comments on Ticket Detail

**Requirement:** The system shall display comments as part of ticket detail.

#### Acceptance Criteria

- [ ] AC-14.1: Ticket detail view includes all comments for that ticket.
- [ ] AC-14.2: Each comment shows message, created by, and created at.
- [ ] AC-14.3: Comments are ordered chronologically (oldest first or approved sort order).
- [ ] AC-14.4: Newly added comments appear on detail view without requiring full session restart.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-14.1 | Open ticket with 3 comments | All 3 comments visible on detail |
| S-14.2 | User adds new comment | Comment appears on detail view |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-14.1 | Ticket has no comments | Detail view shows empty comments state; not an error |

---

### FR-15: Controlled Ticket Lifecycle

**Requirement:** Tickets shall follow a controlled lifecycle with predefined states.

#### Acceptance Criteria

- [ ] AC-15.1: Every ticket exists in exactly one of: Open, In Progress, Resolved, Closed, Cancelled.
- [ ] AC-15.2: New tickets begin in **Open** status (A-02).
- [ ] AC-15.3: No custom or undefined statuses are permitted.
- [ ] AC-15.4: Status is visible on list and detail views.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-15.1 | Create new ticket | Status is Open |
| S-15.2 | Progress ticket through full happy path: Open → In Progress → Resolved → Closed | Each transition succeeds; final status is Closed |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-15.1 | Attempt to set undefined status | Validation error |

---

### FR-16: Allowed Status Transitions

**Requirement:** The system shall permit only defined status transitions.

#### Acceptance Criteria

- [ ] AC-16.1: Open → In Progress is permitted.
- [ ] AC-16.2: In Progress → Resolved is permitted.
- [ ] AC-16.3: Resolved → Closed is permitted.
- [ ] AC-16.4: Open → Cancelled is permitted.
- [ ] AC-16.5: In Progress → Cancelled is permitted.
- [ ] AC-16.6: All five allowed transitions update Updated At and are reflected in list and detail views.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-16.1 | Change Open to In Progress | Status updated to In Progress |
| S-16.2 | Change In Progress to Resolved | Status updated to Resolved |
| S-16.3 | Change Resolved to Closed | Status updated to Closed |
| S-16.4 | Change Open to Cancelled | Status updated to Cancelled |
| S-16.5 | Change In Progress to Cancelled | Status updated to Cancelled |

---

### FR-17: Reject Invalid Transitions

**Requirement:** The system shall reject any transition not listed in FR-16.

#### Acceptance Criteria

- [ ] AC-17.1: Every transition not in the workflow matrix is rejected (BR-05).
- [ ] AC-17.2: Ticket status remains unchanged after a rejected transition.
- [ ] AC-17.3: No partial state update occurs on rejection.

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-17.1 | Open → Resolved | Rejected (EC-01) |
| F-17.2 | Open → Closed | Rejected |
| F-17.3 | Resolved → Open | Rejected (EC-02) |
| F-17.4 | Resolved → In Progress | Rejected |
| F-17.5 | Closed → Open | Rejected (EC-03) |
| F-17.6 | Closed → any status | Rejected (EC-03) |
| F-17.7 | Cancelled → any status | Rejected (EC-04) |
| F-17.8 | In Progress → Open | Rejected |
| F-17.9 | Resolved → Cancelled | Rejected |

---

### FR-18: Backend Rejects Invalid Transitions

**Requirement:** When an invalid transition is attempted, the backend shall reject the request.

#### Acceptance Criteria

- [ ] AC-18.1: Invalid transition requests are rejected by the server regardless of client behavior (BR-06).
- [ ] AC-18.2: Rejection returns a clear error response in consistent format (NFR-18).
- [ ] AC-18.3: Direct API manipulation cannot bypass workflow rules.
- [ ] AC-18.4: Concurrent invalid transition attempts are each rejected independently (EC-15).

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-18.1 | Client sends invalid transition via direct request | Server rejects; status unchanged |
| F-18.2 | Two users simultaneously; one valid and one invalid transition | Valid succeeds or fails on its own merit; invalid is rejected |

---

### FR-19: Frontend Displays Validation Message for Invalid Transitions

**Requirement:** When an invalid transition is attempted, the frontend shall display a meaningful validation message to the user.

#### Acceptance Criteria

- [ ] AC-19.1: User attempting an invalid transition in the UI sees a clear, non-technical validation message (FR-19).
- [ ] AC-19.2: Message identifies that the transition is not allowed (not a generic system error).
- [ ] AC-19.3: UI does not display the ticket as successfully transitioned after rejection.
- [ ] AC-19.4: Frontend may proactively disable invalid transition options **[PENDING — OQ-15]**; at minimum, backend errors must be surfaced meaningfully.

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-19.1 | User selects disallowed status change in UI | Meaningful validation message displayed |
| F-19.2 | Backend rejects transition | Frontend surfaces backend error message to user |

---

### FR-20: Search by Title

**Requirement:** The system shall support searching and/or filtering tickets by title.

#### Acceptance Criteria

- [ ] AC-20.1: User can search tickets by title text.
- [ ] AC-20.2: Search returns tickets whose title matches the search criteria (A-07: partial/contains matching).
- [ ] AC-20.3: Search results are paginated (FR-29).
- [ ] AC-20.4: Search with special characters does not cause system failure (EC-16).

#### Validation Rules

- Search input is sanitized.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-20.1 | Search for keyword present in a ticket title | Matching tickets returned |
| S-20.2 | Search for text matching no titles | Empty results state displayed (EC-10) |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-20.1 | Search with special characters (e.g., `%`, `_`, quotes) | Safe behavior; no error or injection (EC-16) |

---

### FR-21: Filter by Status

**Requirement:** The system shall support filtering tickets by status.

#### Acceptance Criteria

- [ ] AC-21.1: User can filter ticket list by one or more valid status values.
- [ ] AC-21.2: Only tickets matching selected status(es) are returned.
- [ ] AC-21.3: Filter can be combined with other filters (A-08).

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-21.1 | User selects invalid status filter | Validation error |

---

### FR-22: Filter by Priority

**Requirement:** The system shall support filtering tickets by priority.

#### Acceptance Criteria

- [ ] AC-22.1: User can filter ticket list by valid priority value(s).
- [ ] AC-22.2: Only tickets matching selected priority are returned.
- [ ] AC-22.3: Filter can be combined with other filters (A-08).

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-22.1 | User selects invalid priority filter | Validation error |

---

### FR-23: Filter by Assigned User

**Requirement:** The system shall support filtering tickets by assigned user.

#### Acceptance Criteria

- [ ] AC-23.1: User can filter tickets by a specific assigned user.
- [ ] AC-23.2: User can filter for unassigned tickets **[PENDING — OQ-04]**.
- [ ] AC-23.3: Filter can be combined with other filters (A-08).

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-23.1 | Filter by non-existent user | Validation error |

---

### FR-24: Filter by Created User

**Requirement:** The system shall support filtering tickets by created user (creator).

#### Acceptance Criteria

- [ ] AC-24.1: User can filter tickets by the user who created them.
- [ ] AC-24.2: Only tickets created by the selected user are returned.
- [ ] AC-24.3: Filter can be combined with other filters (A-08).

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-24.1 | Filter by non-existent creator | Validation error |

---

### FR-25: Combinable Search and Filter Criteria

**Requirement:** Search and filter criteria may be combinable.

#### Acceptance Criteria

- [ ] AC-25.1: User can apply title search and one or more filters simultaneously (A-08).
- [ ] AC-25.2: Results satisfy all active criteria (logical AND).
- [ ] AC-25.3: User can clear individual or all criteria.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-25.1 | Filter by status = Open AND priority = High | Only Open, High-priority tickets returned |
| S-25.2 | Search title + filter by assigned user | Results match both criteria |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-25.1 | Combined criteria match no tickets | Empty state displayed (EC-10) |

---

### FR-26: CSV Export Capability

**Requirement:** The system shall allow an authenticated user to export tickets to CSV.

#### Acceptance Criteria

- [ ] AC-26.1: Authenticated user can download a CSV file of eligible tickets.
- [ ] AC-26.2: CSV is generated successfully for users with one or more qualifying tickets.
- [ ] AC-26.3: CSV file is readable by standard spreadsheet tools.
- [ ] AC-26.4: Export columns include approved ticket fields **[PENDING — OQ-10; minimum: Title, Description, Priority, Status, Assigned User, Created By, Created At, Updated At]**.

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-26.1 | Unauthenticated export attempt | Access denied |

---

### FR-27: CSV Export Scope Limited to Creator

**Requirement:** CSV export shall include only tickets created by the logged-in user.

#### Acceptance Criteria

- [ ] AC-27.1: Export includes only tickets where authenticated user is Created By (BR-09).
- [ ] AC-27.2: Tickets where user is only Assigned User are excluded.
- [ ] AC-27.3: Scope restriction is enforced server-side (S-04).
- [ ] AC-27.4: Active list filters do not expand export beyond creator scope unless explicitly approved **[PENDING — export filter interaction OQ-10]**.

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-27.1 | User attempts to include others' tickets in export | Export contains only own tickets |
| F-27.2 | User manipulates export request parameters | Server still enforces creator-only scope |

---

### FR-28: CSV Reflects Current Values

**Requirement:** Exported data shall reflect current ticket field values at time of export.

#### Acceptance Criteria

- [ ] AC-28.1: CSV values match ticket field values at the moment export is generated.
- [ ] AC-28.2: A ticket edited immediately before export shows updated values in CSV.
- [ ] AC-28.3: Status, priority, and assignment changes are reflected in export.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-28.1 | User updates ticket priority then exports | CSV shows updated priority |
| S-28.2 | User transitions ticket status then exports | CSV shows current status |

---

### FR-29: Paginated Ticket List

**Requirement:** The ticket list shall be paginated.

#### Acceptance Criteria

- [ ] AC-29.1: Ticket list is never returned as a single unpaginated dataset in normal operation.
- [ ] AC-29.2: Pagination controls or equivalent navigation are available in the UI.
- [ ] AC-29.3: Total count or has-next indication is available to the user **[PENDING — OQ-09]**.
- [ ] AC-29.4: Requesting a page beyond the last returns empty results without error (EC-14).

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-29.1 | 100 tickets exist; page size is 25 | 4 pages available |
| S-29.2 | User on last page | No next page indicator or control disabled |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-29.1 | Invalid page number (zero or negative) | Validation error or default to first page |

---

### FR-30: Page Size Behavior

**Requirement:** Page size behavior and defaults are not specified in source requirements.

#### Acceptance Criteria

- [ ] AC-30.1: A documented default page size is defined and applied consistently **[PENDING — OQ-09]**.
- [ ] AC-30.2: A documented maximum page size is enforced **[PENDING — OQ-09]**.
- [ ] AC-30.3: Page size behavior is consistent between UI and server.
- [ ] AC-30.4: Default and maximum page size are recorded in project documentation when approved.

#### Success Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| S-30.1 | User opens ticket list without specifying page size | Default page size applied |
| S-30.2 | User requests page size within approved maximum | Request honored |

#### Failure Scenarios

| ID | Scenario | Expected Result |
|----|----------|-----------------|
| F-30.1 | User requests page size above maximum | Capped to maximum or validation error |

---

## Business Rules Acceptance

| Rule | Acceptance Condition | Verified By |
|------|---------------------|-------------|
| BR-01 | Unauthenticated access to all features is denied | QA-01, QA-02 |
| BR-02 | Ticket cannot be created without title and description | F-01.2, F-01.3 |
| BR-03 | Created By and Created At are immutable | F-02.1, F-02.2, F-05.4 |
| BR-04 | Updated At changes on successful modification | S-02.2, S-05.1 |
| BR-05 | Only allowed workflow transitions succeed | FR-16, FR-17 |
| BR-06 | Backend rejects invalid transitions regardless of client | FR-18 |
| BR-07 | Comments require existing ticket | FR-13 |
| BR-08 | Comments cannot be created without ticket reference | F-13.1 |
| BR-09 | CSV export limited to creator's tickets | FR-27 |
| BR-10 | No user management features exist | QA-20 |
| BR-11 | Assignment requires valid existing user | F-06.1 |

---

## Edge Case Acceptance

| ID | Scenario | Acceptance Condition |
|----|----------|-------------------|
| EC-01 | Open → Resolved | Rejected; meaningful message (F-17.1, FR-19) |
| EC-02 | Resolved → Open | Rejected (F-17.3) |
| EC-03 | Closed → any state | Rejected (F-17.6) |
| EC-04 | Cancelled → any state | Rejected (F-17.7) |
| EC-05 | Comment on Closed/Cancelled ticket | Allowed unless stakeholder restricts **[PENDING — OQ-06]** |
| EC-06 | Create ticket without assignee | Permitted (S-01.2) |
| EC-07 | Assign to non-existent user | Rejected (F-06.1) |
| EC-08 | Self-assignment | Permitted (S-06.3) |
| EC-09 | Edit Closed ticket | Rejected **[PENDING — OQ-05]** |
| EC-10 | Zero filter results | Empty state; not an error (F-08.1) |
| EC-11 | Export with zero tickets | Empty file or clear message **[PENDING — OQ-11]** |
| EC-12 | Very long title/description | Rejected per approved length limits **[PENDING — OQ-12]** |
| EC-13 | Empty comment | Rejected (F-10.2) |
| EC-14 | Page beyond last | Empty results (F-03.2) |
| EC-15 | Concurrent valid/invalid transitions | Invalid rejected (F-18.2) |
| EC-16 | Special characters in title search | Safe behavior (F-20.1) |
| EC-17 | Historical reference to inactive user | Display per approved rule **[PENDING — OQ-13]** |

---

## Non-Functional Acceptance Criteria

| ID | Requirement | Acceptance Condition |
|----|-------------|---------------------|
| NFR-01 | Python, Django, DRF | Backend uses mandated stack |
| NFR-02 | ReactJS frontend | Frontend uses mandated stack |
| NFR-03 | PostgreSQL | Data persisted in PostgreSQL |
| NFR-04 | Docker / Docker Compose | Application runs via Docker Compose locally |
| NFR-05 | Data persistence | Data survives container restart |
| NFR-06 | Migrations supported | Schema changes applied via migrations |
| NFR-07 | Seed data provided | Seed data available for local dev and testing |
| NFR-08 | Easy local deploy | New developer can deploy using documented steps |
| NFR-17 | Input validation | All FR validation rules enforced server-side |
| NFR-18 | Consistent API responses | Success and error responses follow consistent structure |
| NFR-19 | Centralized exception handling | Unhandled errors return consistent error format |
| NFR-20 | Structured logging | Logs are structured and parseable |
| NFR-21 | Meaningful logging | Key operations and errors are logged |
| NFR-22 | Environment variables | Configuration externalized; no hardcoded secrets |
| NFR-23 | Automated testing | Automated test suite exists and passes in CI |
| NFR-24 | Documentation | README and project docs enable onboarding |

*Architecture and code-quality NFRs (NFR-09 through NFR-16) are verified through code review and project structure inspection, not end-user testing.*

---

## Definition of Done

A feature or user story is **Done** when all of the following are satisfied:

### Functional Completeness

- [ ] All related FR acceptance criteria (AC-xx.x) are implemented and verified.
- [ ] All related success scenarios pass in QA.
- [ ] All related failure scenarios produce expected behavior.
- [ ] Related business rules (BR) are enforced.
- [ ] Related edge cases (EC) are handled per this document.

### Quality

- [ ] Server-side validation exists for all user inputs.
- [ ] Invalid workflow transitions are rejected by the backend with clear errors.
- [ ] Frontend displays meaningful messages for validation and workflow errors.
- [ ] No user management functionality has been introduced (BR-10).
- [ ] CSV export is scoped to creator only and enforced server-side.

### Testing

- [ ] Automated tests cover happy path and primary failure paths.
- [ ] Workflow transition matrix is covered by tests (all allowed succeed; all disallowed fail).
- [ ] Export scope restriction is covered by tests.
- [ ] All automated tests pass in CI.

### Documentation

- [ ] User-facing behavior changes are reflected in project documentation.
- [ ] Any resolved **[PENDING]** items are updated in this document.
- [ ] QA test scenarios for the feature are executed and recorded.

### Review and Sign-Off

- [ ] Code review completed with no blocking issues.
- [ ] Product Owner or delegate accepts criteria as met.

---

## QA Test Scenarios

### QA-01: Authentication Required

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Access ticket list without authentication | Access denied |
| 2 | Access ticket detail without authentication | Access denied |
| 3 | Create ticket without authentication | Access denied |
| 4 | Export CSV without authentication | Access denied |

### QA-02: Ticket Creation — Happy Path

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in as User A | Authenticated session established |
| 2 | Create ticket with valid title and description | Ticket created; status Open |
| 3 | View ticket detail | Created By = User A; all fields present |

### QA-03: Ticket Creation — Validation Failures

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Submit ticket without title | Validation error |
| 2 | Submit ticket without description | Validation error |
| 3 | Submit ticket with whitespace-only title | Validation error |

### QA-04: Full Workflow Happy Path

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Create ticket | Status = Open |
| 2 | Transition to In Progress | Status = In Progress |
| 3 | Transition to Resolved | Status = Resolved |
| 4 | Transition to Closed | Status = Closed |

### QA-05: Workflow — Cancel from Open

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Create ticket (Open) | Status = Open |
| 2 | Transition to Cancelled | Status = Cancelled |

### QA-06: Workflow — Cancel from In Progress

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Create and move ticket to In Progress | Status = In Progress |
| 2 | Transition to Cancelled | Status = Cancelled |

### QA-07: Workflow — Invalid Transitions

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Attempt Open → Resolved | Rejected; meaningful message |
| 2 | Attempt Open → Closed | Rejected; meaningful message |
| 3 | Attempt Resolved → Open | Rejected; meaningful message |
| 4 | Attempt Closed → In Progress | Rejected; meaningful message |
| 5 | Attempt Cancelled → Open | Rejected; meaningful message |
| 6 | Attempt In Progress → Open | Rejected; meaningful message |

### QA-08: Assignment

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Assign ticket to valid user | Assignment saved and visible |
| 2 | Reassign to different valid user | Assignment updated |
| 3 | Assign to self | Assignment succeeds |
| 4 | Assign to non-existent user | Validation error |

### QA-09: Priority Update

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Change priority to valid value | Priority updated |
| 2 | Change priority to invalid value | Validation error |

### QA-10: Comments — Happy Path

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Add valid comment to ticket | Comment visible with author and timestamp |
| 2 | Add second comment as different user | Both comments visible in order |

### QA-11: Comments — Validation

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Submit empty comment | Validation error |
| 2 | Comment on non-existent ticket | Error; comment not created |

### QA-12: Search and Filter

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Search title by partial keyword | Matching tickets returned |
| 2 | Filter by status | Only matching status returned |
| 3 | Filter by priority | Only matching priority returned |
| 4 | Filter by assigned user | Only tickets assigned to user returned |
| 5 | Filter by created user | Only tickets created by user returned |
| 6 | Combine status + priority filters | Results match both criteria |
| 7 | Apply criteria matching no tickets | Empty state displayed |

### QA-13: Pagination

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Open list with more tickets than page size | First page shown; navigation available |
| 2 | Navigate to next page | Different tickets displayed |
| 3 | Request page beyond last | Empty results; no error |

### QA-14: CSV Export — Scope

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in as User A; export CSV | Only User A's created tickets included |
| 2 | Verify ticket assigned to User A but created by User B | Ticket excluded from User A export |
| 3 | Edit ticket before export | CSV reflects current values |

### QA-15: CSV Export — Zero Tickets

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Log in as user with no created tickets; export | Empty file or clear message **[PENDING — OQ-11]** |

### QA-16: Edit Ticket

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Edit title and description on Open ticket | Changes saved; Updated At refreshed |
| 2 | Attempt to edit Created By | Rejected |
| 3 | Attempt to edit Closed ticket **[PENDING — OQ-05]** | Rejected per terminal-state rules |

### QA-17: Immutable System Fields

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Attempt to modify Created By on existing ticket | Rejected |
| 2 | Attempt to modify Created At on existing ticket | Rejected |

### QA-18: Backend Workflow Enforcement

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Submit invalid transition directly (bypassing UI if applicable) | Server rejects; status unchanged |

### QA-19: Data Persistence

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Create ticket and comment | Data saved |
| 2 | Restart application containers | Ticket and comment still present |

### QA-20: Out of Scope — User Management

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Verify no UI or feature for creating users | Not available |
| 2 | Verify no UI or feature for deleting users | Not available |

### QA-21: Special Character Search

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Search title with `%`, `_`, quotes, and slashes | No system failure; safe results (EC-16) |

### QA-22: Concurrent Transition Attempt

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Two users attempt conflicting status changes on same ticket | Valid transition succeeds or fails on merit; invalid rejected (EC-15) |

---

## Final Acceptance Checklist

The system is accepted for release when **all** items below are confirmed.

### Ticket Management

- [ ] FR-01 through FR-09: All acceptance criteria verified
- [ ] Tickets can be created, listed, viewed, edited, assigned, and prioritized
- [ ] Created By and Created At are system-set and immutable
- [ ] Updated At updates on every successful modification

### Comments

- [ ] FR-10 through FR-14: All acceptance criteria verified
- [ ] Comments require a parent ticket and non-empty message
- [ ] Comments display on ticket detail with author and timestamp

### Workflow

- [ ] FR-15 through FR-19: All acceptance criteria verified
- [ ] All five allowed transitions succeed
- [ ] All disallowed transitions are rejected by backend
- [ ] Frontend shows meaningful message on invalid transition attempts
- [ ] Full happy-path workflow (Open → In Progress → Resolved → Closed) passes

### Search, Filter, and Pagination

- [ ] FR-20 through FR-25: All acceptance criteria verified
- [ ] Search by title and filter by status, priority, assigned user, and created user work
- [ ] Combined filters return correct results
- [ ] FR-29 and FR-30: Pagination works with documented defaults and limits

### CSV Export

- [ ] FR-26 through FR-28: All acceptance criteria verified
- [ ] Export produces valid CSV
- [ ] Export includes only tickets created by the logged-in user
- [ ] Export reflects current field values
- [ ] Export scope enforced server-side

### Business Rules

- [ ] BR-01 through BR-11: All business rules verified

### Edge Cases

- [ ] EC-01 through EC-17: All documented edge cases handled per this document
- [ ] All **[PENDING]** items resolved or explicitly accepted by stakeholder

### Non-Functional

- [ ] Application runs locally via Docker Compose
- [ ] Data persists after restart
- [ ] Seed data available for testing
- [ ] Server-side validation on all inputs
- [ ] Consistent error responses
- [ ] Structured logging in place
- [ ] Automated test suite passes
- [ ] Documentation sufficient for onboarding

### Quality and Sign-Off

- [ ] All QA scenarios (QA-01 through QA-22) executed and passed
- [ ] No open blocking defects related to acceptance criteria
- [ ] Definition of Done satisfied for all in-scope features
- [ ] Product Owner or delegate sign-off recorded

---

## Sign-Off Criteria

| Role | Sign-Off Condition |
|------|-------------------|
| **QA Lead** | All QA scenarios executed; results recorded in `artifacts/test-results.md` |
| **Product Owner** | All Must-have FR criteria met; pending items resolved or waived in writing |
| **Technical Lead** | Non-functional criteria met; no blocking quality issues |
| **Stakeholder** | System meets stated business objectives O1–O7 |

### Sign-Off Record

| Role | Name | Date | Signature / Approval |
|------|------|------|---------------------|
| Product Owner | | | |
| QA Lead | | | |
| Technical Lead | | | |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-07-20 | Discovery Team | Initial acceptance criteria derived from `requirements-analysis.md` |

---

*Document status: Ready for QA planning. Criteria marked **[PENDING]** must be updated when corresponding open questions are resolved.*
