# Requirement Analysis

## Purpose

This document captures a structured analysis of business, functional, and non-functional requirements for the internal Support Ticket Management System. It serves as the authoritative reference for design, implementation, acceptance testing, and stakeholder alignment during the discovery phase.

---

## Project Overview

The organization requires an internal **Support Ticket Management System** to enable employees to submit, track, assign, collaborate on, and resolve support requests through a controlled workflow.

The application is intended exclusively for **internal users**. User accounts are pre-populated in the system; provisioning and administration of users is explicitly outside the scope of this project.

Core capabilities include ticket lifecycle management, team assignment, threaded collaboration via comments, search and filtering, and personal CSV export of tickets created by the authenticated user.

---

## Business Problem

Employees currently lack a centralized, standardized mechanism to raise, track, and resolve internal support requests. Without a dedicated system, support activity is likely fragmented across informal channels (email, chat, spreadsheets), leading to:

- Poor visibility into open and unresolved requests
- Difficulty assigning ownership and tracking accountability
- Inconsistent handling of request priority and status
- Limited ability to search historical requests
- No self-service record of tickets an employee has submitted

The organization needs a single internal platform that enforces a consistent workflow, preserves an audit trail of ticket activity, and improves collaboration between requesters and support staff.

---

## Project Objectives

| # | Objective |
|---|-----------|
| O1 | Provide a centralized system for creating and managing internal support tickets |
| O2 | Enable assignment and reassignment of tickets to appropriate team members |
| O3 | Support collaboration through comments attached to tickets |
| O4 | Enforce a controlled ticket lifecycle with predefined, validated state transitions |
| O5 | Allow users to search and filter tickets by key attributes |
| O6 | Allow users to export a CSV of tickets they personally created |
| O7 | Deliver a maintainable, testable, and deployable solution aligned with stated technology and quality standards |

---

## Stakeholders

| Stakeholder | Interest | Primary Concerns |
|-------------|----------|------------------|
| **Employees (Ticket Creators)** | Submit and track their own support requests | Ease of use, visibility of status, ability to export personal history |
| **Support Team Members / Assignees** | Receive, work on, and resolve assigned tickets | Clear assignment, priority, status updates, collaboration via comments |
| **IT / Operations** | Operate and support the application | Reliability, deployability, logging, data persistence |
| **Development Team** | Build and maintain the system | Clear requirements, modularity, testability, consistent standards |
| **Product Owner / Business Sponsor** | Ensure the solution meets organizational needs | Scope control, delivery timeline, acceptance criteria |
| **QA / Testers** | Validate behavior against requirements | Testable rules, defined workflows, edge case clarity |
| **Security / Compliance** (if applicable) | Protect internal data | Access control, input validation, auditability |

---

## Scope

### In Scope

- Authentication against pre-existing user records (login/session or token-based access assumed; mechanism to be defined)
- Creating support tickets with all specified fields
- Viewing a paginated list of tickets
- Viewing complete ticket details
- Editing ticket information
- Assigning and reassigning tickets to users
- Updating ticket priority
- Adding comments to tickets
- Enforcing the defined ticket workflow and rejecting invalid transitions
- Searching and filtering tickets by title, status, priority, assigned user, and created user
- Exporting to CSV only tickets created by the logged-in user
- Input validation on all user-submitted data
- Consistent API error responses and centralized exception handling
- Structured logging
- Database persistence across application restarts
- Database migrations and seed data for local development
- Local deployment via Docker and Docker Compose
- Automated testing and project documentation

### Out of Scope

- User management (creating, updating, deleting, or administering user accounts)
- External or public-facing access
- Customer or vendor portal functionality
- Email, SMS, or push notifications
- File attachments on tickets or comments
- SLA tracking, escalation policies, or automated routing
- Reporting dashboards or analytics beyond CSV export
- Integration with external identity providers, ticketing systems, or HR systems (unless later added)
- Mobile-native applications
- Multi-tenant or multi-organization support

---

## Functional Requirements

Requirements are numbered for traceability.

### Ticket Management

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | The system shall allow an authenticated user to create a support ticket with a title and description | Must |
| FR-02 | The system shall record priority, status, assigned user, created by, created at, and updated at on each ticket | Must |
| FR-03 | The system shall display a paginated list of tickets to authenticated users | Must |
| FR-04 | The system shall allow a user to view complete details of a ticket | Must |
| FR-05 | The system shall allow authorized users to edit ticket information | Must |
| FR-06 | The system shall allow a ticket to be assigned or reassigned to a user | Must |
| FR-07 | The system shall allow ticket priority to be updated | Must |
| FR-08 | The system shall support searching and filtering tickets (see Search requirements) | Must |
| FR-09 | The system shall allow a user to export to CSV only the tickets they created | Must |

#### Ticket Fields

| Field | Description | Notes |
|-------|-------------|-------|
| Title | Short summary of the request | Required on create |
| Description | Detailed explanation of the issue or request | Required on create |
| Priority | Indicates urgency | Allowed values not specified — see Open Questions |
| Status | Current workflow state | Governed by workflow rules |
| Assigned User | User responsible for the ticket | May be unassigned — see Open Questions |
| Created By | User who created the ticket | System-set; immutable |
| Created At | Timestamp of creation | System-set; immutable |
| Updated At | Timestamp of last modification | System-maintained |

### Comments

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-10 | The system shall allow authenticated users to add comments to any ticket | Must |
| FR-11 | Each comment shall be associated with exactly one ticket | Must |
| FR-12 | Each comment shall record the message, created by, and created at | Must |
| FR-13 | Comments shall not exist without a parent ticket | Must |
| FR-14 | The system shall display comments as part of ticket detail | Must |

#### Comment Fields

| Field | Description |
|-------|-------------|
| Ticket | Parent ticket reference |
| Message | Comment body text |
| Created By | User who authored the comment |
| Created At | Timestamp of comment creation |

### Ticket Workflow

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-15 | Tickets shall follow a controlled lifecycle with predefined states | Must |
| FR-16 | The system shall permit only the following status transitions: | Must |
| | Open → In Progress | |
| | In Progress → Resolved | |
| | Resolved → Closed | |
| | Open → Cancelled | |
| | In Progress → Cancelled | |
| FR-17 | The system shall reject any transition not listed above | Must |
| FR-18 | When an invalid transition is attempted, the backend shall reject the request | Must |
| FR-19 | When an invalid transition is attempted, the frontend shall display a meaningful validation message to the user | Must |

#### Workflow States (Implied)

| State | Description |
|-------|-------------|
| Open | Ticket created and awaiting work |
| In Progress | Ticket is actively being worked on |
| Resolved | Work completed; pending closure |
| Closed | Ticket fully completed |
| Cancelled | Ticket withdrawn or abandoned |

**Initial status on creation:** Not explicitly stated — assumed **Open** (see Assumptions).

### Search and Filtering

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-20 | The system shall support searching and/or filtering tickets by title | Must |
| FR-21 | The system shall support filtering tickets by status | Must |
| FR-22 | The system shall support filtering tickets by priority | Must |
| FR-23 | The system shall support filtering tickets by assigned user | Must |
| FR-24 | The system shall support filtering tickets by created user (creator) | Must |
| FR-25 | Search and filter criteria may be combinable | Should — not explicitly stated |

### CSV Export

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-26 | The system shall allow an authenticated user to export tickets to CSV | Must |
| FR-27 | CSV export shall include only tickets created by the logged-in user | Must |
| FR-28 | Exported data shall reflect current ticket field values at time of export | Must |

### List and Pagination

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-29 | The ticket list shall be paginated | Must |
| FR-30 | Page size behavior and defaults are not specified | — |

---

## Non-functional Requirements

### Technology and Platform

| ID | Requirement | Category |
|----|-------------|----------|
| NFR-01 | Backend shall use Python, Django, and Django REST Framework | Technology |
| NFR-02 | Frontend shall use ReactJS | Technology |
| NFR-03 | Database shall be PostgreSQL | Technology |
| NFR-04 | Application shall be containerized using Docker and Docker Compose | Deployment |
| NFR-05 | Data shall persist after application or container restart | Reliability |
| NFR-06 | The system shall support database migrations | Maintainability |
| NFR-07 | Seed data shall be provided for local development and testing | Developer Experience |
| NFR-08 | The system shall be easy to deploy locally | Developer Experience |

### Quality and Architecture (Stated Expectations)

| ID | Requirement | Category |
|----|-------------|----------|
| NFR-09 | Solution shall use a production-quality folder structure | Maintainability |
| NFR-10 | Solution shall follow layered architecture | Maintainability |
| NFR-11 | Solution shall apply the Service Layer pattern | Maintainability |
| NFR-12 | Solution shall follow SOLID principles | Maintainability |
| NFR-13 | Solution shall follow Clean Code principles | Maintainability |
| NFR-14 | Frontend shall use reusable React components | Maintainability |
| NFR-15 | APIs shall be RESTful | Interoperability |
| NFR-16 | Solution shall be modular and maintainable | Maintainability |

### API and Error Handling

| ID | Requirement | Category |
|----|-------------|----------|
| NFR-17 | All user input shall be validated | Correctness / Security |
| NFR-18 | API responses shall be consistent in structure | Usability |
| NFR-19 | Exception handling shall be centralized | Maintainability |

### Observability

| ID | Requirement | Category |
|----|-------------|----------|
| NFR-20 | The system shall implement structured logging | Observability |
| NFR-21 | Logging shall be meaningful and support troubleshooting | Observability |

### Configuration

| ID | Requirement | Category |
|----|-------------|----------|
| NFR-22 | Configuration shall use environment variables | Security / Portability |

### Testing and Documentation

| ID | Requirement | Category |
|----|-------------|----------|
| NFR-23 | Solution shall include automated testing | Quality |
| NFR-24 | Solution shall include clear documentation | Maintainability |

---

## Business Rules

| ID | Rule |
|----|------|
| BR-01 | Only internal authenticated users may access the system |
| BR-02 | A ticket must have a title and description at creation |
| BR-03 | Created By and Created At are set by the system at ticket creation and shall not be user-editable |
| BR-04 | Updated At shall reflect the most recent modification to the ticket |
| BR-05 | Status transitions shall strictly follow the allowed workflow; all other transitions are invalid |
| BR-06 | Invalid status transitions shall be rejected by the backend regardless of frontend behavior |
| BR-07 | A comment must always belong to an existing ticket |
| BR-08 | A comment cannot be created without a ticket reference |
| BR-09 | CSV export is limited to tickets where the logged-in user is the creator (Created By) |
| BR-10 | Users are pre-populated; the system shall not provide user lifecycle management |
| BR-11 | Assigned User must reference a valid existing user when assignment is performed |

---

## User Roles

The business requirements do not define explicit role-based permissions. The following **implied user categories** are derived from described behavior. Formal role definitions require stakeholder confirmation.

| Role | Description | Implied Capabilities |
|------|-------------|----------------------|
| **Authenticated Employee** | Any internal user with system access | Create tickets; view ticket lists and details; add comments; search and filter; export own created tickets |
| **Assignee** | A user designated as Assigned User on a ticket | Work on assigned tickets; potentially update status, priority, and details — scope not fully defined |
| **Ticket Creator** | The user recorded as Created By | Full visibility of own submitted tickets; CSV export limited to own tickets |

### Permission Ambiguities (Require Clarification)

- Who may edit a ticket — only the creator, assignee, or any authenticated user?
- Who may assign or reassign tickets — any user, or a restricted group?
- Who may change ticket status — creator, assignee, either, or any user?
- Who may view the ticket list — all tickets in the system, or only tickets the user created or is assigned to?
- Are there administrative or support-lead roles with elevated privileges?

Until clarified, requirements imply a **flat permission model** where any authenticated internal user can perform all ticket and comment operations. This may not reflect organizational intent.

---

## Assumptions

| ID | Assumption |
|----|------------|
| A-01 | Users are pre-seeded in the database with sufficient attributes to support authentication and display (e.g., name, identifier) |
| A-02 | New tickets are created with an initial status of **Open** |
| A-03 | Priority is a discrete enumerated value (e.g., Low, Medium, High) — exact values to be confirmed |
| A-04 | All authenticated internal users share the same functional permissions unless roles are defined later |
| A-05 | The ticket list displays tickets the user is permitted to see — visibility rules to be confirmed |
| A-06 | Pagination applies to the ticket list endpoint and UI |
| A-07 | Search by title supports partial or full text matching — exact behavior to be confirmed |
| A-08 | Filters can be applied in combination (e.g., status + priority) |
| A-09 | CSV export includes standard ticket fields; exact column set to be confirmed |
| A-10 | Timestamps are stored and displayed in a consistent timezone strategy (UTC recommended) |
| A-11 | Authentication mechanism (session, JWT, etc.) will be defined during design without expanding into user management |
| A-12 | "Edit ticket information" includes title, description, priority, assignment, and status (where transition is valid) |

---

## Constraints

| ID | Constraint |
|----|------------|
| C-01 | Python / Django / DRF backend — technology mandate |
| C-02 | ReactJS frontend — technology mandate |
| C-03 | PostgreSQL database — technology mandate |
| C-04 | Docker and Docker Compose for local deployment — technology mandate |
| C-05 | No user management functionality may be built |
| C-06 | Internal users only — no public access |
| C-07 | Workflow transitions are fixed; no ad-hoc or custom states without scope change |
| C-08 | CSV export restricted to creator's own tickets — non-negotiable per requirements |
| C-09 | Solution must support database migrations for schema evolution |
| C-10 | Configuration must be externalized via environment variables |

---

## Risks

| ID | Risk | Impact | Likelihood | Mitigation Direction |
|----|------|--------|------------|----------------------|
| R-01 | Undefined user roles and permissions lead to over-permissive or incorrect access | High | High | Clarify roles and authorization matrix before design |
| R-02 | Ambiguous ticket visibility (all tickets vs. own/assigned) causes privacy or usability issues | High | High | Define list visibility rules with stakeholders |
| R-03 | Unspecified priority values cause inconsistent UI and validation | Medium | Medium | Agree on priority enum and default |
| R-04 | Unclear edit rules on terminal states (Closed, Cancelled) lead to invalid operations | Medium | Medium | Define immutability rules per status |
| R-05 | Search performance degrades with large ticket volumes | Medium | Low (initially) | Define pagination and indexing strategy during design |
| R-06 | Concurrent updates (two users editing/assigning same ticket) cause lost updates | Medium | Medium | Define optimistic locking or last-write expectations |
| R-07 | CSV export of large personal datasets impacts performance | Low | Medium | Define export limits or async export if needed |
| R-08 | Seed data insufficient for realistic workflow testing | Medium | Medium | Define seed scenarios covering all states and transitions |
| R-09 | Scope creep from implied features (notifications, attachments, dashboards) | High | Medium | Enforce documented in/out of scope |
| R-10 | Workflow rigidity may not match real support processes | Medium | Medium | Validate workflow with support team; document future enhancements |

---

## Dependencies

| ID | Dependency | Description |
|----|------------|-------------|
| D-01 | Pre-populated user data | User records must exist before tickets can reference Created By or Assigned User |
| D-02 | Authentication approach | Login/session strategy must be agreed upon without building user management |
| D-03 | Docker runtime | Developers and CI require Docker and Docker Compose |
| D-04 | PostgreSQL | Database instance available in local and deployment environments |
| D-05 | Stakeholder decisions | Resolution of open questions (roles, visibility, field enums) blocks final acceptance criteria |
| D-06 | Seed data specification | Representative users and tickets needed for development and QA |

---

## Edge Cases

| ID | Scenario | Expected Behavior (Pending Confirmation) |
|----|----------|------------------------------------------|
| EC-01 | User attempts Open → Resolved (skipping In Progress) | Rejected by backend; meaningful frontend message |
| EC-02 | User attempts Resolved → Open (reopen) | Rejected — not in allowed transitions |
| EC-03 | User attempts Closed → any state | Rejected — terminal state behavior undefined for edits |
| EC-04 | User attempts Cancelled → any state | Rejected — terminal state behavior undefined for edits |
| EC-05 | Comment added to a Cancelled or Closed ticket | Not specified — assume allowed unless restricted |
| EC-06 | Ticket created with no assigned user | Likely permitted — assignment optional at creation |
| EC-07 | Assign ticket to non-existent user | Rejected by validation |
| EC-08 | Assign ticket to self | Not specified — likely permitted |
| EC-09 | Edit ticket fields while in Closed status | Not specified — likely prohibited |
| EC-10 | Filter combination returns zero results | Display empty state; not an error |
| EC-11 | CSV export when user has created zero tickets | Export empty file or display message — to be confirmed |
| EC-12 | Very long title or description | Validation limits not specified |
| EC-13 | Empty comment message | Should be rejected by validation |
| EC-14 | Pagination beyond last page | Return empty results page |
| EC-15 | Simultaneous status update and invalid transition | Backend enforces workflow; second request rejected |
| EC-16 | Search with special characters in title | Input sanitized; safe query behavior |
| EC-17 | Deleted or deactivated user referenced on historical ticket | User management out of scope — display strategy for inactive users undefined |

---

## Validation Requirements

### Ticket Validation

| Field / Action | Validation Rule |
|----------------|-----------------|
| Title | Required on create; length limits to be defined |
| Description | Required on create; length limits to be defined |
| Priority | Required; must be a valid predefined value |
| Status | Must be a valid workflow state; transitions must follow business rules |
| Assigned User | If provided, must reference an existing user |
| Status transition | Must match allowed transition matrix; otherwise reject |

### Comment Validation

| Field / Action | Validation Rule |
|----------------|-----------------|
| Ticket | Required; must reference an existing ticket |
| Message | Required; non-empty; length limits to be defined |
| Created By | System-set from authenticated user |

### Search and Filter Validation

| Input | Validation Rule |
|-------|-----------------|
| Status filter | Must be a valid status value |
| Priority filter | Must be a valid priority value |
| Assigned User filter | Must reference a valid user if specified |
| Created User filter | Must reference a valid user if specified |
| Title search | Sanitized input; behavior (contains, exact) to be defined |

### Export Validation

| Rule | Description |
|------|-------------|
| Scope | Only tickets where authenticated user equals Created By |
| Authorization | User must be authenticated |

### General

- All user input shall be validated on the server regardless of client-side validation
- Validation failures shall return clear, consistent error messages
- Invalid workflow transitions shall return a specific, user-comprehensible error message

---

## Security Considerations

| ID | Consideration |
|----|---------------|
| S-01 | System is internal-only; network access should be restricted appropriately in deployment |
| S-02 | All endpoints require authentication; anonymous access is not permitted |
| S-03 | Authorization rules must be defined and enforced server-side — not relied upon in the frontend alone |
| S-04 | CSV export must be strictly scoped to the authenticated user's created tickets — enforced server-side |
| S-05 | All user input must be validated and sanitized to prevent injection attacks |
| S-06 | Sensitive configuration shall be supplied via environment variables, not hardcoded |
| S-07 | Structured logs must not contain passwords, tokens, or unnecessary PII |
| S-08 | Error responses must not expose internal stack traces or system details in production |
| S-09 | CSRF and CORS policies must align with chosen authentication model during design |
| S-10 | Rate limiting on authentication and export endpoints should be considered |

---

## Performance Considerations

| ID | Consideration |
|----|---------------|
| P-01 | Ticket list must be paginated to avoid unbounded data retrieval |
| P-02 | Search and filter operations should perform adequately as ticket volume grows |
| P-03 | Ticket detail views including comments should load within acceptable response times for typical comment volumes |
| P-04 | CSV export may need size limits or streaming for users with large ticket histories |
| P-05 | Database indexing strategy (to be defined in design) should support common filter and search fields |
| P-06 | Concurrent read/write patterns should be considered for assignment and status updates |

Initial scale assumptions are not provided. The system should be designed for moderate internal organizational use with the ability to optimize as volume increases.

---

## Future Enhancements

The following are explicitly **out of scope** for the current project but represent logical evolution paths:

| # | Enhancement |
|---|-------------|
| FE-01 | Email or in-app notifications on assignment, status change, or new comments |
| FE-02 | File attachments on tickets and comments |
| FE-03 | Role-based access control with admin and support-lead roles |
| FE-04 | SLA tracking, due dates, and escalation rules |
| FE-05 | Ticket categories, tags, or custom fields |
| FE-06 | Full audit history of field-level changes |
| FE-07 | Dashboards and analytics (volume, resolution time, assignee workload) |
| FE-08 | Integration with corporate SSO or identity providers |
| FE-09 | Ability to reopen closed tickets |
| FE-10 | Bulk operations (bulk assign, bulk status update) |
| FE-11 | Export of all tickets for managers or admins |
| FE-12 | Full-text search across description and comments |

---

## Open Questions

| ID | Question | Impact Area |
|----|----------|-------------|
| OQ-01 | What are the allowed priority values and the default priority on creation? | Ticket creation, filtering, validation |
| OQ-02 | What ticket list visibility should users have — all tickets, only own tickets, or own plus assigned? | Authorization, UI design |
| OQ-03 | Who is permitted to edit, assign, and change status on a ticket? | Authorization |
| OQ-04 | Can tickets be unassigned, or is assignment mandatory at some point? | Workflow, validation |
| OQ-05 | What actions are permitted on tickets in Closed or Cancelled states? | Workflow, edit rules |
| OQ-06 | Can comments be added to Closed or Cancelled tickets? | Comments, workflow |
| OQ-07 | Is title search partial (contains), prefix, or exact match? | Search behavior |
| OQ-08 | Can multiple filters be combined in a single query? | Search UX |
| OQ-09 | What is the default and maximum page size for pagination? | List UX, API contract |
| OQ-10 | What columns are included in the CSV export? | Export feature |
| OQ-11 | What should happen when exporting with zero qualifying tickets — empty file or user message? | Export UX |
| OQ-12 | Are there maximum length constraints for title, description, and comment message? | Validation |
| OQ-13 | How should the system display users who no longer exist but are referenced on historical tickets? | Data integrity, UX |
| OQ-14 | Is authentication via session, JWT, or another mechanism? | Security, design |
| OQ-15 | Should the frontend prevent invalid transitions proactively, or only surface backend errors? | UX — both are required per spec; degree of client-side guard to confirm |
| OQ-16 | Are there any categories or types of support tickets, or is a single ticket type sufficient? | Data model, UI |
| OQ-17 | Is concurrent edit conflict detection required? | Data integrity |

---

## Requirement Summary

| Category | Count |
|----------|-------|
| Functional requirements (FR) | 30 |
| Non-functional requirements (NFR) | 24 |
| Business rules (BR) | 11 |
| Stated edge cases (EC) | 17 |
| Open questions (OQ) | 17 |
| Identified risks (R) | 10 |

### Core Deliverables (Must Have)

1. Ticket CRUD with assignment, priority, and workflow enforcement
2. Comment collaboration on tickets
3. Paginated ticket list with search and filter
4. Personal CSV export (creator scope only)
5. Validated, consistent, logged, and tested RESTful application
6. Dockerized local deployment with migrations and seed data

### Critical Path to Implementation

The following items **must be resolved** before design and acceptance criteria can be finalized:

1. User roles and authorization matrix (OQ-02, OQ-03)
2. Priority enumeration and defaults (OQ-01)
3. Ticket list visibility rules (OQ-02)
4. Behavior on terminal ticket states (OQ-05, OQ-06)
5. Search and pagination specifics (OQ-07, OQ-08, OQ-09)

---

## Recommendations

The following recommendations are intended to strengthen requirements clarity and reduce rework before implementation begins.

### 1. Define an Authorization Matrix

The single largest gap is the absence of role-based permissions. Before design begins, stakeholders should produce a simple matrix documenting which roles can create, view, edit, assign, change status, comment, and export tickets. Even if all internal users share equal permissions initially, documenting that decision explicitly prevents incorrect assumptions.

### 2. Clarify Ticket List Visibility

Specify whether users see all organizational tickets, only tickets they created, only tickets assigned to them, or a union of both. This decision affects privacy, usability, and authorization across the entire application.

### 3. Specify Priority Enumeration

Document allowed priority values (e.g., Low, Medium, High, Critical), the default on creation, and whether priority can be changed in all workflow states.

### 4. Document Terminal State Behavior

Define whether Closed and Cancelled tickets are read-only, whether comments are still allowed, and whether any role can reopen a ticket (currently not supported by workflow — confirm this is intentional).

### 5. Formalize the Workflow as a Transition Table

Publish a stakeholder-approved transition table (current state × target state → allowed/denied) and pair it with user-facing error messages for each denied transition. This becomes direct input for acceptance criteria and test cases.

### 6. Agree on Search and Pagination Defaults

Define title search semantics (contains vs. exact), whether filters are combinable, default page size, maximum page size, and sort order defaults (e.g., newest first).

### 7. Specify CSV Export Contract

Document exact export columns, filename convention, date format, handling of empty exports, and whether filters apply to exports or only the creator scope.

### 8. Set Field Validation Limits

Define maximum lengths and required fields for title, description, and comment message. Agree on whether HTML or markdown is permitted or plain text only.

### 9. Resolve Concurrent Edit Expectations

State whether last-write-wins is acceptable or whether conflict detection is required when two users update the same ticket simultaneously.

### 10. Expand Seed Data Requirements

Define seed data scenarios that cover: tickets in every workflow state, tickets with and without assignees, tickets with multiple comments, and users in different implied roles. This reduces development and QA friction.

### 11. Add Acceptance Criteria per Requirement

Translate numbered requirements (FR, NFR, BR) into testable acceptance criteria in `acceptance-criteria.md` before implementation starts, with special attention to workflow rejection paths and export scope restrictions.

### 12. Validate Workflow with Support Staff

Confirm with the support team that the linear workflow (no reopen, no skip to Resolved) matches real processes. If not, capture changes as formal scope amendments rather than informal adjustments during development.

---

*Document status: Discovery phase — pending stakeholder review and resolution of open questions.*
