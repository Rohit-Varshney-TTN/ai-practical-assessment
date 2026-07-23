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
    return HttpResponse.json(makeTicketDetail({ id: String(params.ticketId) }));
  }),

  http.patch(apiUrl("/api/v1/tickets/:ticketId/"), async ({ request, params }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    const body = (await request.json()) as Record<string, unknown>;
    return HttpResponse.json(makeTicket({ id: String(params.ticketId), ...body }));
  }),

  http.get(apiUrl("/api/v1/tickets/"), ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    return HttpResponse.json(paginate(defaultTickets));
  }),

  http.post(apiUrl("/api/v1/tickets/"), async ({ request }) => {
    if (!isAuthorized(request)) {
      return HttpResponse.json(
        errorBody("AUTHENTICATION_REQUIRED", "Authentication credentials were not provided."),
        { status: 401 },
      );
    }
    const body = (await request.json()) as Record<string, unknown>;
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
