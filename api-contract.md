# API Contract

## Purpose

This document defines the RESTful API contract for the internal **Support Ticket Management System**. It specifies endpoints, request/response formats, validation rules, and error conventions for frontend, backend, and QA teams.

**Base URL (development):** `http://localhost:8000`

**Scope:** API specification only — no Django views, serializers, or implementation code.

**Reference documents:** `requirements-analysis.md`, `acceptance-criteria.md`, `design-notes.md`, `data-model.md`

---

## API Versioning Strategy

| Aspect | Policy |
|--------|--------|
| **Strategy** | URL path versioning |
| **Current version** | `v1` |
| **Prefix** | All endpoints under `/api/v1/` |
| **Breaking changes** | Require a new version (`/api/v2/`) |
| **Non-breaking changes** | Additive fields in responses; new optional query parameters |
| **Deprecation** | `Sunset` HTTP header on deprecated endpoints; minimum 90-day notice |
| **OpenAPI** | Schema available at `/api/v1/schema/`; interactive docs at `/api/v1/docs/` |

### Version Rules

- Clients must target `/api/v1/` explicitly.
- Response schemas may include fields not yet consumed by the client (forward compatibility).
- Clients must ignore unknown response fields.
- Enum values are stable within a major version; new enum values are non-breaking.

---

## Authentication

| Aspect | Policy |
|--------|--------|
| **Mechanism** | JWT Bearer tokens via `djangorestframework-simplejwt` |
| **Header** | `Authorization: Bearer <access_token>` |
| **Access token TTL** | 15 minutes |
| **Refresh token TTL** | 7 days |
| **Unauthenticated access** | Only `/api/v1/health/`, `/api/v1/health/ready/`, `/api/v1/auth/login/`, `/api/v1/auth/token/refresh/` |

---

## Response Format Standard

### Single Resource (Success)

Returns the resource object directly at the top level — no wrapper.

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "VPN access not working"
}
```

### Collection (Success — Paginated)

```json
{
  "count": 142,
  "next": "http://localhost:8000/api/v1/tickets/?page=2&page_size=25",
  "previous": null,
  "results": []
}
```

### Datetime Format

All timestamps are ISO 8601 in UTC with `Z` suffix:

```text
2026-07-20T10:30:00Z
```

### Enum Value Format

API uses `snake_case` string values matching the database enums:

| Domain | Values |
|--------|--------|
| `ticket_status` | `open`, `in_progress`, `resolved`, `closed`, `cancelled` |
| `ticket_priority` | `low`, `medium`, `high`, `critical` |

### Shared Object Schemas

#### `UserSummary`

Embedded representation of a user (no password).

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "alice@company.com",
  "first_name": "Alice",
  "last_name": "Johnson"
}
```

#### `Ticket`

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "VPN access not working",
  "description": "Cannot connect to corporate VPN since this morning.",
  "priority": "high",
  "status": "open",
  "assigned_user": {
    "id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
    "email": "bob@company.com",
    "first_name": "Bob",
    "last_name": "Smith"
  },
  "created_by": {
    "id": "6ba7b811-9dad-11d1-80b4-00c04fd430c8",
    "email": "alice@company.com",
    "first_name": "Alice",
    "last_name": "Johnson"
  },
  "created_at": "2026-07-20T09:00:00Z",
  "updated_at": "2026-07-20T09:00:00Z"
}
```

`assigned_user` is `null` when the ticket is unassigned.

#### `Comment`

```json
{
  "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "ticket_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "I have restarted the VPN client but the issue persists.",
  "created_by": {
    "id": "6ba7b811-9dad-11d1-80b4-00c04fd430c8",
    "email": "alice@company.com",
    "first_name": "Alice",
    "last_name": "Johnson"
  },
  "created_at": "2026-07-20T10:15:00Z"
}
```

#### `TokenPair`

```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

## Error Response Standard

All error responses use a consistent envelope:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable summary of the error.",
    "details": [
      {
        "field": "field_name",
        "message": "Specific validation or business rule message."
      }
    ],
    "request_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `error.code` | string | Machine-readable error identifier |
| `error.message` | string | User-comprehensible summary |
| `error.details` | array | Field-level errors; empty array if not applicable |
| `error.request_id` | string (UUID) | Correlation ID; matches `X-Request-ID` response header |

### Standard Error Codes

| Code | HTTP Status | When |
|------|-------------|------|
| `VALIDATION_ERROR` | 400 | Invalid input format or field validation failure |
| `AUTHENTICATION_REQUIRED` | 401 | Missing or invalid access token |
| `AUTHENTICATION_FAILED` | 401 | Invalid login credentials |
| `PERMISSION_DENIED` | 403 | Authenticated but not authorized |
| `NOT_FOUND` | 404 | Resource does not exist |
| `CONFLICT` | 409 | State conflict (rare in v1) |
| `INVALID_STATUS_TRANSITION` | 422 | Disallowed workflow transition |
| `TICKET_NOT_EDITABLE` | 422 | Edit attempted on `closed` or `cancelled` ticket |
| `RATE_LIMITED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Unhandled server error |

### Error Response Headers

| Header | Description |
|--------|-------------|
| `X-Request-ID` | Request correlation ID (present on all responses) |
| `Retry-After` | Seconds to wait (present on `429` responses) |

---

## Pagination Strategy

| Aspect | Policy |
|--------|--------|
| **Style** | Page-number pagination |
| **Default page** | `1` |
| **Default page size** | `25` |
| **Maximum page size** | `100` |
| **Query parameters** | `page`, `page_size` |
| **Response fields** | `count`, `next`, `previous`, `results` |
| **Invalid page** | Returns empty `results` array (not an error) |
| **Applies to** | `GET /api/v1/tickets/`, `GET /api/v1/users/`, `GET /api/v1/tickets/{id}/comments/` |

### Example

```http
GET /api/v1/tickets/?page=2&page_size=25
```

---

## Search & Filter Parameters

Applies to `GET /api/v1/tickets/`.

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `search` | string | Case-insensitive partial match on `title` | `?search=vpn` |
| `status` | enum | Filter by ticket status | `?status=open` |
| `priority` | enum | Filter by priority | `?priority=high` |
| `assigned_user` | UUID | Filter by assigned user ID | `?assigned_user={uuid}` |
| `created_by` | UUID | Filter by creator user ID | `?created_by={uuid}` |
| `ordering` | string | Sort field; prefix `-` for descending | `?ordering=-created_at` |
| `page` | integer | Page number (≥ 1) | `?page=1` |
| `page_size` | integer | Results per page (1–100) | `?page_size=25` |

### Filter Combination

- Multiple filters combine with logical **AND**.
- Example: `?status=open&priority=high&assigned_user={uuid}`

### Allowed `ordering` Values

| Value | Description |
|-------|-------------|
| `created_at` | Oldest first |
| `-created_at` | Newest first **(default)** |
| `updated_at` | Least recently updated first |
| `-updated_at` | Most recently updated first |
| `priority` | Lowest priority first |
| `-priority` | Highest priority first |
| `title` | Alphabetical A–Z |
| `-title` | Alphabetical Z–A |

Invalid `ordering` values return `400 VALIDATION_ERROR`.

---

## Rate Limiting

| Endpoint Group | Limit |
|----------------|-------|
| Anonymous | 100 requests / hour |
| Authenticated | 1000 requests / hour |
| `POST /api/v1/auth/login/` | 20 requests / hour per IP |
| `GET /api/v1/tickets/export/` | 10 requests / hour per user |

Exceeded limits return `429 RATE_LIMITED` with `Retry-After` header.

---

## Endpoints

### Endpoint Index

| # | Name | Method | URL |
|---|------|--------|-----|
| 1 | Health — Liveness | GET | `/api/v1/health/` |
| 2 | Health — Readiness | GET | `/api/v1/health/ready/` |
| 3 | Login | POST | `/api/v1/auth/login/` |
| 4 | Refresh Token | POST | `/api/v1/auth/token/refresh/` |
| 5 | List Users | GET | `/api/v1/users/` |
| 6 | List Tickets | GET | `/api/v1/tickets/` |
| 7 | Create Ticket | POST | `/api/v1/tickets/` |
| 8 | Retrieve Ticket | GET | `/api/v1/tickets/{id}/` |
| 9 | Update Ticket | PATCH | `/api/v1/tickets/{id}/` |
| 10 | Transition Ticket Status | POST | `/api/v1/tickets/{id}/transition/` |
| 11 | Export Tickets CSV | GET | `/api/v1/tickets/export/` |
| 12 | List Comments | GET | `/api/v1/tickets/{id}/comments/` |
| 13 | Create Comment | POST | `/api/v1/tickets/{id}/comments/` |

---

### 1. Health — Liveness

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Health — Liveness |
| **HTTP Method** | `GET` |
| **URL** | `/api/v1/health/` |
| **Purpose** | Confirm the API process is running. Used by container orchestrators for liveness probes. |
| **Authentication Requirement** | None |

#### Request Parameters

None.

#### Request Body

None.

#### Response Body

```json
{
  "status": "ok"
}
```

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | `{ "status": "ok" }` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `500` | `INTERNAL_ERROR` | Process unhealthy |

#### Validation Rules

None.

#### Business Rules

None.

#### Possible HTTP Status Codes

`200`, `500`

---

### 2. Health — Readiness

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Health — Readiness |
| **HTTP Method** | `GET` |
| **URL** | `/api/v1/health/ready/` |
| **Purpose** | Confirm the API can serve traffic, including database connectivity. |
| **Authentication Requirement** | None |

#### Request Parameters

None.

#### Request Body

None.

#### Response Body

```json
{
  "status": "ok",
  "database": "ok"
}
```

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | `{ "status": "ok", "database": "ok" }` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `503 Service Unavailable` | `INTERNAL_ERROR` | Database unreachable |

#### Validation Rules

None.

#### Business Rules

None.

#### Possible HTTP Status Codes

`200`, `503`, `500`

---

### 3. Login

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Login |
| **HTTP Method** | `POST` |
| **URL** | `/api/v1/auth/login/` |
| **Purpose** | Authenticate a pre-seeded user and obtain JWT access and refresh tokens. |
| **Authentication Requirement** | None |

#### Request Parameters

None.

#### Request Body

```json
{
  "email": "alice@company.com",
  "password": "string"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `email` | string (email) | Yes | User email address |
| `password` | string | Yes | User password |

#### Response Body

`TokenPair` object.

```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | `TokenPair` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `400` | `VALIDATION_ERROR` | Missing or malformed email/password |
| `401` | `AUTHENTICATION_FAILED` | Invalid credentials or inactive user |
| `429` | `RATE_LIMITED` | Too many login attempts |

#### Validation Rules

| Field | Rule |
|-------|------|
| `email` | Required; valid email format |
| `password` | Required; non-empty |

#### Business Rules

| Rule | Description |
|------|-------------|
| BR-01 | Only active pre-seeded users may authenticate |
| BR-10 | No user registration endpoint exists |

#### Possible HTTP Status Codes

`200`, `400`, `401`, `429`, `500`

---

### 4. Refresh Token

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Refresh Token |
| **HTTP Method** | `POST` |
| **URL** | `/api/v1/auth/token/refresh/` |
| **Purpose** | Obtain a new access token using a valid refresh token. |
| **Authentication Requirement** | None (refresh token in body) |

#### Request Parameters

None.

#### Request Body

```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `refresh` | string | Yes | Valid refresh token |

#### Response Body

```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | `{ "access": "..." }` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `400` | `VALIDATION_ERROR` | Missing refresh token |
| `401` | `AUTHENTICATION_REQUIRED` | Invalid or expired refresh token |

#### Validation Rules

| Field | Rule |
|-------|------|
| `refresh` | Required; non-empty string |

#### Business Rules

None.

#### Possible HTTP Status Codes

`200`, `400`, `401`, `500`

---

### 5. List Users

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | List Users |
| **HTTP Method** | `GET` |
| **URL** | `/api/v1/users/` |
| **Purpose** | Return a paginated list of active users for assignment dropdowns. Not a user management endpoint. |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `page` | integer | No | `1` | Page number |
| `page_size` | integer | No | `25` | Results per page (max 100) |
| `search` | string | No | — | Partial match on email, first name, or last name |

#### Request Body

None.

#### Response Body

Paginated `UserSummary` collection.

```json
{
  "count": 4,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
      "email": "bob@company.com",
      "first_name": "Bob",
      "last_name": "Smith"
    }
  ]
}
```

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | Paginated `UserSummary` list |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |

#### Validation Rules

| Parameter | Rule |
|-----------|------|
| `page` | Positive integer |
| `page_size` | Integer 1–100 |

#### Business Rules

| Rule | Description |
|------|-------------|
| BR-10 | Read-only list; no create, update, or delete |
| — | Only `is_active = true` users returned |

#### Possible HTTP Status Codes

`200`, `401`, `429`, `500`

---

### 6. List Tickets

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | List Tickets |
| **HTTP Method** | `GET` |
| **URL** | `/api/v1/tickets/` |
| **Purpose** | Return a paginated, searchable, filterable list of all tickets. |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

See [Search & Filter Parameters](#search--filter-parameters).

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `search` | string | No | — | Partial title search |
| `status` | enum | No | — | Filter by status |
| `priority` | enum | No | — | Filter by priority |
| `assigned_user` | UUID | No | — | Filter by assignee |
| `created_by` | UUID | No | — | Filter by creator |
| `ordering` | string | No | `-created_at` | Sort order |
| `page` | integer | No | `1` | Page number |
| `page_size` | integer | No | `25` | Results per page |

#### Request Body

None.

#### Response Body

Paginated `Ticket` collection (without embedded comments).

```json
{
  "count": 42,
  "next": "http://localhost:8000/api/v1/tickets/?page=2",
  "previous": null,
  "results": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "title": "VPN access not working",
      "description": "Cannot connect to corporate VPN since this morning.",
      "priority": "high",
      "status": "open",
      "assigned_user": { "id": "...", "email": "bob@company.com", "first_name": "Bob", "last_name": "Smith" },
      "created_by": { "id": "...", "email": "alice@company.com", "first_name": "Alice", "last_name": "Johnson" },
      "created_at": "2026-07-20T09:00:00Z",
      "updated_at": "2026-07-20T09:00:00Z"
    }
  ]
}
```

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | Paginated `Ticket` list |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `400` | `VALIDATION_ERROR` | Invalid filter, ordering, or page_size value |
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |

#### Validation Rules

| Parameter | Rule |
|-----------|------|
| `status` | Must be valid `ticket_status` enum if provided |
| `priority` | Must be valid `ticket_priority` enum if provided |
| `assigned_user` | Must be valid UUID of existing user if provided |
| `created_by` | Must be valid UUID of existing user if provided |
| `page_size` | Integer 1–100 |
| `ordering` | Must be in allowed ordering list |

#### Business Rules

| Rule | Description |
|------|-------------|
| DD-03 | All authenticated users see all tickets |
| FR-29 | Results are always paginated |

#### Possible HTTP Status Codes

`200`, `400`, `401`, `429`, `500`

---

### 7. Create Ticket

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Create Ticket |
| **HTTP Method** | `POST` |
| **URL** | `/api/v1/tickets/` |
| **Purpose** | Create a new support ticket. |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

None.

#### Request Body

```json
{
  "title": "VPN access not working",
  "description": "Cannot connect to corporate VPN since this morning.",
  "priority": "high",
  "assigned_user_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8"
}
```

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `title` | string | Yes | — | Ticket title (1–200 chars) |
| `description` | string | Yes | — | Ticket description (1–5000 chars) |
| `priority` | enum | No | `medium` | Ticket priority |
| `assigned_user_id` | UUID | No | `null` | Assignee user ID |

#### Response Body

`Ticket` object.

#### Success Response

| Status | Body |
|--------|------|
| `201 Created` | `Ticket` with `status: "open"` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `400` | `VALIDATION_ERROR` | Missing/invalid title, description, priority, or assignee |
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |
| `404` | `NOT_FOUND` | `assigned_user_id` references non-existent user |

#### Validation Rules

| Field | Rule |
|-------|------|
| `title` | Required; 1–200 characters; non-empty after trim |
| `description` | Required; 1–5000 characters; non-empty after trim |
| `priority` | Optional; must be valid `ticket_priority` enum |
| `assigned_user_id` | Optional; must reference existing active user |

#### Business Rules

| Rule | Description |
|------|-------------|
| BR-02 | Title and description required |
| BR-03 | `created_by` set to authenticated user; `created_at` set automatically |
| A-02 | `status` defaults to `open` |
| DD-04 | `priority` defaults to `medium` if omitted |
| DD-05 | `assigned_user_id` may be omitted (unassigned ticket) |
| BR-11 | Assignee must be a valid existing user when provided |

#### Possible HTTP Status Codes

`201`, `400`, `401`, `404`, `429`, `500`

---

### 8. Retrieve Ticket

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Retrieve Ticket |
| **HTTP Method** | `GET` |
| **URL** | `/api/v1/tickets/{id}/` |
| **Purpose** | Return complete ticket details including embedded comments. |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | UUID (path) | Yes | Ticket ID |

#### Request Body

None.

#### Response Body

`Ticket` object with embedded `comments` array.

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "VPN access not working",
  "description": "Cannot connect to corporate VPN since this morning.",
  "priority": "high",
  "status": "open",
  "assigned_user": { "id": "...", "email": "bob@company.com", "first_name": "Bob", "last_name": "Smith" },
  "created_by": { "id": "...", "email": "alice@company.com", "first_name": "Alice", "last_name": "Johnson" },
  "created_at": "2026-07-20T09:00:00Z",
  "updated_at": "2026-07-20T09:00:00Z",
  "comments": [
    {
      "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
      "ticket_id": "550e8400-e29b-41d4-a716-446655440000",
      "message": "Restarted VPN client, issue persists.",
      "created_by": { "id": "...", "email": "alice@company.com", "first_name": "Alice", "last_name": "Johnson" },
      "created_at": "2026-07-20T10:15:00Z"
    }
  ]
}
```

Comments are ordered by `created_at` ascending (oldest first).

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | `Ticket` with `comments` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |
| `404` | `NOT_FOUND` | Ticket does not exist |

#### Validation Rules

| Parameter | Rule |
|-----------|------|
| `id` | Valid UUID format |

#### Business Rules

| Rule | Description |
|------|-------------|
| DD-03 | All authenticated users may view any ticket |
| FR-14 | Comments included in detail response |

#### Possible HTTP Status Codes

`200`, `401`, `404`, `500`

---

### 9. Update Ticket

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Update Ticket |
| **HTTP Method** | `PATCH` |
| **URL** | `/api/v1/tickets/{id}/` |
| **Purpose** | Partially update ticket fields (title, description, priority, assignment). Does **not** change status — use the transition endpoint. |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | UUID (path) | Yes | Ticket ID |

#### Request Body

At least one field required. All fields optional individually.

```json
{
  "title": "Updated title",
  "description": "Updated description with more detail.",
  "priority": "critical",
  "assigned_user_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | No | Updated title (1–200 chars) |
| `description` | string | No | Updated description (1–5000 chars) |
| `priority` | enum | No | Updated priority |
| `assigned_user_id` | UUID or `null` | No | Assign, reassign, or unassign (`null`) |

> **Note:** `status` is **not** accepted on this endpoint. Use `POST /api/v1/tickets/{id}/transition/`.

#### Response Body

Updated `Ticket` object (without embedded comments).

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | Updated `Ticket` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `400` | `VALIDATION_ERROR` | Invalid field values; empty body; `status` field provided |
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |
| `404` | `NOT_FOUND` | Ticket or assignee user not found |
| `422` | `TICKET_NOT_EDITABLE` | Ticket is `closed` or `cancelled` |

#### Validation Rules

| Field | Rule |
|-------|------|
| `title` | If provided: 1–200 chars; non-empty after trim |
| `description` | If provided: 1–5000 chars; non-empty after trim |
| `priority` | If provided: valid `ticket_priority` enum |
| `assigned_user_id` | If provided: valid UUID of existing active user, or `null` to unassign |
| `status` | **Rejected** if present — use transition endpoint |

#### Business Rules

| Rule | Description |
|------|-------------|
| BR-04 | `updated_at` refreshed on successful update |
| BR-03 | `created_by` and `created_at` are immutable |
| DD-06 | `closed` and `cancelled` tickets reject field edits |
| DD-02 | Any authenticated user may edit non-terminal tickets |
| BR-11 | Assignee must reference valid user when not null |
| EC-08 | Self-assignment permitted |

#### Possible HTTP Status Codes

`200`, `400`, `401`, `404`, `422`, `429`, `500`

---

### 10. Transition Ticket Status

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Transition Ticket Status |
| **HTTP Method** | `POST` |
| **URL** | `/api/v1/tickets/{id}/transition/` |
| **Purpose** | Change ticket workflow status following the allowed transition matrix. Dedicated endpoint for explicit status changes (FR-15–FR-19). |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | UUID (path) | Yes | Ticket ID |

#### Request Body

```json
{
  "status": "in_progress"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `status` | enum | Yes | Target `ticket_status` value |

#### Response Body

Updated `Ticket` object (without embedded comments).

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | Updated `Ticket` with new `status` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `400` | `VALIDATION_ERROR` | Missing or invalid `status` value |
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |
| `404` | `NOT_FOUND` | Ticket does not exist |
| `422` | `INVALID_STATUS_TRANSITION` | Transition not allowed from current state |
| `422` | `TICKET_NOT_EDITABLE` | Ticket already in terminal state (`closed`, `cancelled`) |

##### Example Error Response (Invalid Transition)

```json
{
  "error": {
    "code": "INVALID_STATUS_TRANSITION",
    "message": "Cannot transition from open to resolved.",
    "details": [
      {
        "field": "status",
        "message": "Allowed transitions from open: in_progress, cancelled."
      }
    ],
    "request_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

#### Validation Rules

| Field | Rule |
|-------|------|
| `status` | Required; must be valid `ticket_status` enum |

#### Business Rules

| Rule | Description |
|------|-------------|
| BR-05 | Only allowed transitions permitted |
| BR-06 | Rejected transitions do not change ticket state |
| BR-04 | `updated_at` refreshed on successful transition |

#### Allowed Transitions

| Current Status | Allowed Target Statuses |
|----------------|------------------------|
| `open` | `in_progress`, `cancelled` |
| `in_progress` | `resolved`, `cancelled` |
| `resolved` | `closed` |
| `closed` | *(none — terminal)* |
| `cancelled` | *(none — terminal)* |

#### Denied Transitions (Examples)

| Attempted | Result |
|-----------|--------|
| `open` → `resolved` | `422 INVALID_STATUS_TRANSITION` |
| `open` → `closed` | `422 INVALID_STATUS_TRANSITION` |
| `resolved` → `open` | `422 INVALID_STATUS_TRANSITION` |
| `in_progress` → `open` | `422 INVALID_STATUS_TRANSITION` |
| `closed` → `in_progress` | `422 TICKET_NOT_EDITABLE` |
| `cancelled` → `open` | `422 TICKET_NOT_EDITABLE` |

#### Possible HTTP Status Codes

`200`, `400`, `401`, `404`, `422`, `429`, `500`

---

### 11. Export Tickets CSV

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Export Tickets CSV |
| **HTTP Method** | `GET` |
| **URL** | `/api/v1/tickets/export/` |
| **Purpose** | Download a CSV file containing only tickets created by the authenticated user (FR-26–FR-28, BR-09). |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

None. Export scope is always the authenticated user's created tickets. Client-supplied filter parameters are **ignored** for scope (server-enforced).

#### Request Body

None.

#### Response Body

`text/csv` file stream.

**Content-Type:** `text/csv`

**Content-Disposition:** `attachment; filename="my-tickets-{YYYY-MM-DD}.csv"`

#### CSV Columns

| Column | Description |
|--------|-------------|
| `id` | Ticket UUID |
| `title` | Ticket title |
| `description` | Ticket description |
| `priority` | Priority enum value |
| `status` | Status enum value |
| `assigned_user_email` | Assignee email or empty |
| `created_by_email` | Creator email |
| `created_at` | ISO 8601 UTC timestamp |
| `updated_at` | ISO 8601 UTC timestamp |

#### Example CSV

```csv
id,title,description,priority,status,assigned_user_email,created_by_email,created_at,updated_at
550e8400-e29b-41d4-a716-446655440000,VPN access not working,Cannot connect to VPN,high,open,bob@company.com,alice@company.com,2026-07-20T09:00:00Z,2026-07-20T09:00:00Z
```

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | CSV file (headers present even if zero data rows) |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |
| `429` | `RATE_LIMITED` | Export rate limit exceeded |

#### Validation Rules

None (no input parameters).

#### Business Rules

| Rule | Description |
|------|-------------|
| BR-09 | Export includes only tickets where `created_by` equals authenticated user |
| FR-28 | Values reflect current state at time of export |
| DD-12 | Returns header row with zero data rows when user has no created tickets |
| S-04 | Scope enforced server-side; client parameters cannot expand scope |

#### Possible HTTP Status Codes

`200`, `401`, `429`, `500`

---

### 12. List Comments

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | List Comments |
| **HTTP Method** | `GET` |
| **URL** | `/api/v1/tickets/{id}/comments/` |
| **Purpose** | Return a paginated list of comments for a ticket. Alternative to embedded comments on ticket detail. |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `id` | UUID (path) | Yes | — | Ticket ID |
| `page` | integer | No | `1` | Page number |
| `page_size` | integer | No | `25` | Results per page (max 100) |

#### Request Body

None.

#### Response Body

Paginated `Comment` collection.

```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
      "ticket_id": "550e8400-e29b-41d4-a716-446655440000",
      "message": "Restarted VPN client, issue persists.",
      "created_by": { "id": "...", "email": "alice@company.com", "first_name": "Alice", "last_name": "Johnson" },
      "created_at": "2026-07-20T10:15:00Z"
    }
  ]
}
```

#### Success Response

| Status | Body |
|--------|------|
| `200 OK` | Paginated `Comment` list (ordered by `created_at` ascending) |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |
| `404` | `NOT_FOUND` | Ticket does not exist |

#### Validation Rules

| Parameter | Rule |
|-----------|------|
| `id` | Valid UUID |
| `page_size` | Integer 1–100 |

#### Business Rules

| Rule | Description |
|------|-------------|
| FR-14 | Comments displayed as part of ticket collaboration |
| DD-07 | Comments permitted on tickets in any status including terminal states |

#### Possible HTTP Status Codes

`200`, `401`, `404`, `429`, `500`

---

### 13. Create Comment

| Attribute | Value |
|-----------|-------|
| **Endpoint Name** | Create Comment |
| **HTTP Method** | `POST` |
| **URL** | `/api/v1/tickets/{id}/comments/` |
| **Purpose** | Add a comment to an existing ticket. |
| **Authentication Requirement** | Required (`Bearer` token) |

#### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | UUID (path) | Yes | Ticket ID |

#### Request Body

```json
{
  "message": "I have restarted the VPN client but the issue persists."
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | Yes | Comment text (1–2000 chars) |

#### Response Body

`Comment` object.

#### Success Response

| Status | Body |
|--------|------|
| `201 Created` | `Comment` |

#### Error Responses

| Status | Code | When |
|--------|------|------|
| `400` | `VALIDATION_ERROR` | Missing or empty message; exceeds max length |
| `401` | `AUTHENTICATION_REQUIRED` | Missing or invalid token |
| `404` | `NOT_FOUND` | Ticket does not exist |

#### Validation Rules

| Field | Rule |
|-------|------|
| `message` | Required; 1–2000 characters; non-empty after trim |

#### Business Rules

| Rule | Description |
|------|-------------|
| BR-07 | Comment must belong to existing ticket |
| BR-08 | Comment cannot be created without ticket reference |
| FR-12 | `created_by` set to authenticated user; `created_at` set automatically |
| DD-07 | Comments allowed on tickets in any status |
| EC-13 | Empty message rejected |

#### Possible HTTP Status Codes

`201`, `400`, `401`, `404`, `429`, `500`

---

## Workflow Transition Reference

Dedicated endpoint: `POST /api/v1/tickets/{id}/transition/`

```mermaid
stateDiagram-v2
    [*] --> open : POST /tickets/

    open --> in_progress : transition
    open --> cancelled : transition

    in_progress --> resolved : transition
    in_progress --> cancelled : transition

    resolved --> closed : transition

    closed --> [*]
    cancelled --> [*]
```

---

## Requirement Traceability

| Requirement | Endpoint(s) |
|-------------|-------------|
| FR-01 | `POST /api/v1/tickets/` |
| FR-02 | All ticket endpoints |
| FR-03, FR-29 | `GET /api/v1/tickets/` |
| FR-04, FR-14 | `GET /api/v1/tickets/{id}/` |
| FR-05 | `PATCH /api/v1/tickets/{id}/` |
| FR-06 | `PATCH /api/v1/tickets/{id}/` (`assigned_user_id`) |
| FR-07 | `PATCH /api/v1/tickets/{id}/` (`priority`) |
| FR-08, FR-20–FR-25 | `GET /api/v1/tickets/` (search/filter params) |
| FR-09, FR-26–FR-28 | `GET /api/v1/tickets/export/` |
| FR-10–FR-13 | `POST /api/v1/tickets/{id}/comments/` |
| FR-15–FR-19 | `POST /api/v1/tickets/{id}/transition/` |
| BR-01 | All endpoints except health and login |
| BR-09 | `GET /api/v1/tickets/export/` |
| BR-10 | `GET /api/v1/users/` (read-only; no user CRUD) |

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-07-20 | Initial API contract |

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| `data-model.md` | Field names and enums map to this contract |
| `design-notes.md` | Architecture and design decisions |
| `acceptance-criteria.md` | QA scenarios validate this contract |

---

*Document status: Approved for implementation (M-09).*
