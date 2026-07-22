# Debugging Notes

## Purpose

This artifact documents debugging sessions, including symptoms, investigation
steps, root cause analysis, and resolutions. It preserves institutional knowledge
for future troubleshooting.

---

## Issue 1 — CSV export test cannot run under MSW/jsdom

### Issue Summary

Frontend tests for the ticket-list CSV export failed because the request could
not be intercepted/serialized by the mock network layer.

### Symptoms

- `TicketListPage` export assertions errored instead of completing.
- The failure pointed at the XHR response handling rather than app logic.

### Environment

Frontend test stack: Vitest + jsdom + MSW (`msw/node`), Axios client with
`responseType: "blob"` for the export request.

### Investigation Steps

1. Confirmed non-export calls (list, detail, comments) worked through MSW → the
   MSW setup itself was fine.
2. Narrowed the failure to the export call specifically.
3. Identified that `exportTicketsCsv` uses an XHR `blob` response type, which the
   MSW/jsdom XHR bridge cannot serialize.

### Root Cause

`blob` response bodies are not supported by the MSW/jsdom XHR bridge, so the
otherwise-real network path cannot be exercised for that one call.

### Resolution

Partially mocked **only** `exportTicketsCsv` with `vi.mock` in
`TicketListPage.test.tsx` (using `importOriginal` so every other export from the
service module remains real). All other network behavior still runs through the
real service + MSW stack. Documented as a known trade-off in
`frontend/docs/TESTING.md` and `artifacts/test-results.md`.

### Prevention and Follow-Up

- Keep the mock boundary as narrow as possible (one function, not the module).
- If a production-grade download path is added, consider a fetch-based download
  that MSW can intercept natively.

---

## Issue 2 — `?ordering=priority` returned the wrong order

### Issue Summary

Sorting tickets by priority produced a lexical order instead of severity order.

### Symptoms

`GET /tickets/?ordering=priority` returned `critical, high, low, medium`
(alphabetical) rather than `low → critical` by urgency.

### Environment

Backend DRF `OrderingFilter` applied directly to the `priority` `CharField`.

### Investigation Steps

1. Confirmed `priority` was whitelisted for ordering and the values stored are
   `low/medium/high/critical`.
2. Observed the order matched alphabetical sorting of those strings.
3. Found `TicketPriority.sort_order` (1–4) already existed but was unused by the
   ordering logic.

### Root Cause

Ordering sorted the raw string column; there was no mapping from priority value
to severity rank.

### Resolution

Added a `Case/When` annotation (`priority_rank`) in `TicketOrderingFilter` and
remapped `priority`/`-priority` to it, so ordering reflects severity. Covered by
`test_list_tickets_orders_by_priority_severity`.

### Prevention and Follow-Up

Prefer explicit severity ranks for any enum whose lexical and semantic orders
differ.

---

## Issue 3 — Extra query per comment when serializing

### Issue Summary

Serializing comments issued an additional query per comment (N+1).

### Symptoms

`CommentReadSerializer` dereferenced the related `ticket` while the querysets
only `select_related("created_by")`.

### Investigation Steps

1. Reviewed the serializer field: `ticket_id = UUIDField(source="ticket.id")`.
2. Noted `source="ticket.id"` forces loading the related `Ticket` object.
3. Confirmed the raw FK id (`comment.ticket_id`) is already available without a
   join.

### Root Cause

Using `source="ticket.id"` traverses the relation instead of reading the FK
column already present on the row.

### Resolution

Changed to `ticket_id = serializers.UUIDField(read_only=True)`, which reads the
FK column directly — no join, no N+1.

### Prevention and Follow-Up

When exposing a foreign-key id, read the `<fk>_id` attribute rather than
`<fk>.id`.
