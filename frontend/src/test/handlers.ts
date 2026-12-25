import { http, HttpResponse } from "msw";

import {
  getAllowedTicketTransitions,
  isTicketTransitionAllowed,
} from "@/constants/ticketWorkflow";
import type { ApiErrorDetail } from "@/types/api";
import type { Ticket, TicketStatus } from "@/types/ticket";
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

const ticketStatusById = new Map<string, TicketStatus>();

function ticketStatusFor(id: string, fallback: TicketStatus): TicketStatus {
  return ticketStatusById.get(id) ?? fallback;
}

const authenticatedUserId = defaultUsers[0]!.id;

const defaultTickets = [
  makeTicket({
    id: "ticket-1",
    title: "Login page returns 500",
    priority: "high",
    status: "open",
    created_by: defaultUsers[0],
  }),
  makeTicket({
    id: "ticket-2",
    title: "Dashboard chart is empty",
    priority: "medium",
    status: "in_progress",
    created_by: defaultUsers[1],
  }),
];

function ticketsForListRequest(request: Request, tickets: typeof defaultTickets) {
  const scope = new URL(request.url).searchParams.get("scope");
  if (scope === "mine") {
    return tickets.filter((ticket) => ticket.created_by.id === authenticatedUserId);
  }
  return tickets;
}

const testTokens = {
  access: "test-access-token",
  refresh: "test-refresh-token",
};

function isAuthorized(request: Request): boolean {
  const authorization = request.headers.get("Authorization");
  return typeof authorization === "string" && authorization.startsWith("Bearer ");
}

/**
 * Default happy-path handlers. Individual tests override specific endpoints via
 * `server.use(...)` to exercise loading, empty, and failure scenarios.
 * Export is registered before the `:ticketId` detail handler so the literal
 * `/export/` segment is not captured as a ticket id.
 */
export const handlers = [
  http.get(apiUrl("/api/v1/auth/csrf/"), () =>
    HttpResponse.json({ csrfToken: "test-csrf-token" }),
  ),

  http.post(apiUrl("/api/v1/auth/login/"), async ({ request }) => {
    const body = (await request.json()) as { email: string; password: string };
    if (body.email === "alice@company.com" && body.password === "ChangeMe123!") {
      return HttpResponse.json({
        access: testTokens.access,
        refresh: testTokens.refresh,
        user: defaultUsers[0],
      });
    }
    return HttpResponse.json(
      errorBody("AUTHENTICATION_FAILED", "Invalid email or password."),
      { status: 401 },
    );
  }),

  http.post(apiUrl("/api/v1/auth/token/refresh/"), async ({ request }) => {
    const body = (await request.json()) as { refresh?: string };
    if (body.refresh === testTokens.refresh) {
      return HttpResponse.json({ access: testTokens.access });
    }
    return HttpResponse.json(
      errorBody("AUTHENTICATION_REQUIRED", "Token is invalid or expired."),
      { status: 401 },
    );
  }),

  http.post(apiUrl("/api/v1/auth/logout/"), () => new HttpResponse(null, { status: 204 })),

  http.get(apiUrl("/api/v1/auth/me/"), ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    return HttpResponse.json(defaultUsers[0]);
  }),

  http.get(apiUrl("/api/v1/tickets/analytics/"), ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }

    return HttpResponse.json({
      kpis: {
        total_tickets: defaultTickets.length,
        open_in_progress: 2,
        resolved_closed: 0,
        high_critical: 1,
        avg_resolution_seconds: null,
      },
      tickets_over_time: [
        { period_start: "2026-01-10", created: 1, resolved: 0 },
        { period_start: "2026-01-11", created: 1, resolved: 0 },
      ],
      by_status: [
        { status: "open", count: 1, percentage: 50 },
        { status: "in_progress", count: 1, percentage: 50 },
        { status: "resolved", count: 0, percentage: 0 },
        { status: "closed", count: 0, percentage: 0 },
        { status: "cancelled", count: 0, percentage: 0 },
      ],
      by_priority: [
        { priority: "high", count: 1, percentage: 50 },
        { priority: "medium", count: 1, percentage: 50 },
        { priority: "low", count: 0, percentage: 0 },
        { priority: "critical", count: 0, percentage: 0 },
      ],
      priority_status_matrix: [
        { priority: "high", status: "open", count: 1 },
        { priority: "medium", status: "in_progress", count: 1 },
      ],
      urgent_tickets: defaultTickets,
      meta: {
        start_date: "2026-01-10",
        end_date: "2026-01-16",
        granularity: "day",
      },
    });
  }),

  http.get(apiUrl("/api/v1/tickets/export/"), ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    return HttpResponse.text("id,title\nticket-1,Login page returns 500\n", {
      headers: {
        "Content-Type": "text/csv",
        "Content-Disposition": 'attachment; filename="my-tickets-2026-01-11.csv"',
      },
    });
  }),

  http.get(apiUrl("/api/v1/tickets/:ticketId/comments/"), ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    return HttpResponse.json(paginate([]));
  }),

  http.post(apiUrl("/api/v1/tickets/:ticketId/comments/"), async ({ request, params }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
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

  http.get(apiUrl("/api/v1/tickets/:ticketId/"), ({ request, params }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    const ticketId = String(params.ticketId);
    const base = makeTicketDetail({ id: ticketId });
    return HttpResponse.json(
      makeTicketDetail({
        id: ticketId,
        status: ticketStatusFor(ticketId, base.status),
      }),
    );
  }),

  http.post(apiUrl("/api/v1/tickets/:ticketId/transition/"), async ({ request, params }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }

    const ticketId = String(params.ticketId);
    const body = (await request.json()) as { status?: TicketStatus };
    const nextStatus = body.status;
    if (!nextStatus) {
      return HttpResponse.json(
        errorBody("VALIDATION_ERROR", "Status is required.", [
          { field: "status", message: "This field is required." },
        ]),
        { status: 400 },
      );
    }

    const currentStatus = ticketStatusFor(ticketId, "open");
    if (!isTicketTransitionAllowed(currentStatus, nextStatus)) {
      return HttpResponse.json(
        errorBody(
          "INVALID_STATUS_TRANSITION",
          `Cannot transition from ${currentStatus} to ${nextStatus}.`,
          [
            {
              field: "status",
              message: `Allowed transitions from ${currentStatus}: ${getAllowedTicketTransitions(currentStatus).join(", ")}.`,
            },
          ],
        ),
        { status: 422 },
      );
    }

    ticketStatusById.set(ticketId, nextStatus);
    return HttpResponse.json(makeTicket({ id: ticketId, status: nextStatus }));
  }),

  http.patch(apiUrl("/api/v1/tickets/:ticketId/"), async ({ request, params }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    const body = (await request.json()) as Partial<Ticket>;
    return HttpResponse.json(makeTicket({ id: String(params.ticketId), ...body }));
  }),

  http.get(apiUrl("/api/v1/tickets/"), ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    const tickets = ticketsForListRequest(request, defaultTickets);
    return HttpResponse.json(paginate(tickets));
  }),

  http.post(apiUrl("/api/v1/tickets/"), async ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    const body = (await request.json()) as Partial<Ticket>;
    return HttpResponse.json(makeTicket({ id: "ticket-created", ...body }), { status: 201 });
  }),

  http.get(apiUrl("/api/v1/users/"), ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    return HttpResponse.json(paginate(defaultUsers));
  }),
];

export { testTokens };
