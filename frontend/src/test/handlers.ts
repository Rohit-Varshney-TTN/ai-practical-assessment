import { http, HttpResponse } from "msw";

import type { ApiErrorDetail } from "@/types/api";
import { appEnv } from "@/utils/env";
import { makeTicket, makeTicketDetail, makeUser, paginate } from "@/test/factories";

/** Build an absolute URL matching the base axios uses at runtime. */
export function apiUrl(path: string): string {
  return `${appEnv.apiBaseUrl}${path}`;
}

/** Standard error envelope mirroring `api-contract.md`. */
export function errorBody(
  code: string,
  message: string,
  details: ApiErrorDetail[] = [],
) {
  return {
    error: {
      code,
      message,
      details,
      request_id: "test-request-id",
    },
  };
}

const defaultUsers = [
  makeUser({ id: "user-1", first_name: "Alice", last_name: "Anderson" }),
  makeUser({ id: "user-2", email: "bob@example.com", first_name: "Bob", last_name: "Brown" }),
];

const defaultTickets = [
  makeTicket({ id: "ticket-1", title: "Login page returns 500", priority: "high", status: "open" }),
  makeTicket({ id: "ticket-2", title: "Dashboard chart is empty", priority: "medium", status: "in_progress" }),
];

/**
 * Default happy-path handlers. Individual tests override specific endpoints via
 * `server.use(...)` to exercise loading, empty, and failure scenarios.
 * Export is registered before the `:ticketId` detail handler so the literal
 * `/export/` segment is not captured as a ticket id.
 */
export const handlers = [
  http.get(apiUrl("/api/v1/tickets/export/"), () =>
    HttpResponse.text("id,title\nticket-1,Login page returns 500\n", {
      headers: {
        "Content-Type": "text/csv",
        "Content-Disposition": 'attachment; filename="my-tickets-2026-01-11.csv"',
      },
    }),
  ),

  http.get(apiUrl("/api/v1/tickets/:ticketId/comments/"), () =>
    HttpResponse.json(paginate([])),
  ),

  http.post(apiUrl("/api/v1/tickets/:ticketId/comments/"), async ({ request, params }) => {
    const body = (await request.json()) as { message: string };
    return HttpResponse.json(
      {
        id: "comment-new",
        ticket_id: String(params.ticketId),
        message: body.message,
        created_by: defaultUsers[0],
        created_at: "2026-01-12T08:00:00Z",
      },
      { status: 201 },
    );
  }),

  http.get(apiUrl("/api/v1/tickets/:ticketId/"), ({ params }) =>
    HttpResponse.json(makeTicketDetail({ id: String(params.ticketId) })),
  ),

  http.patch(apiUrl("/api/v1/tickets/:ticketId/"), async ({ request, params }) => {
    const body = (await request.json()) as Record<string, unknown>;
    return HttpResponse.json(makeTicket({ id: String(params.ticketId), ...body }));
  }),

  http.get(apiUrl("/api/v1/tickets/"), () => HttpResponse.json(paginate(defaultTickets))),

  http.post(apiUrl("/api/v1/tickets/"), async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    return HttpResponse.json(makeTicket({ id: "ticket-created", ...body }), { status: 201 });
  }),

  http.get(apiUrl("/api/v1/users/"), () => HttpResponse.json(paginate(defaultUsers))),
];
