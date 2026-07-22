import type { PaginatedResponse } from "@/types/api";
import type { Comment } from "@/types/comment";
import type { Ticket, TicketDetail } from "@/types/ticket";
import type { UserSummary } from "@/types/user";

/**
 * Deterministic test data factories.
 *
 * Every factory accepts overrides so individual tests can express only the
 * fields they care about while keeping the rest stable and realistic.
 */

export function makeUser(overrides: Partial<UserSummary> = {}): UserSummary {
  return {
    id: "user-1",
    email: "alice@example.com",
    first_name: "Alice",
    last_name: "Anderson",
    ...overrides,
  };
}

export function makeTicket(overrides: Partial<Ticket> = {}): Ticket {
  return {
    id: "ticket-1",
    title: "Login page returns 500",
    description: "Users cannot sign in since the last deploy.",
    priority: "high",
    status: "open",
    assigned_user: makeUser(),
    created_by: makeUser({ id: "user-2", email: "bob@example.com", first_name: "Bob", last_name: "Brown" }),
    created_at: "2026-01-10T09:00:00Z",
    updated_at: "2026-01-11T10:30:00Z",
    ...overrides,
  };
}

export function makeComment(overrides: Partial<Comment> = {}): Comment {
  return {
    id: "comment-1",
    ticket_id: "ticket-1",
    message: "Investigating the root cause now.",
    created_by: makeUser(),
    created_at: "2026-01-11T11:00:00Z",
    ...overrides,
  };
}

export function makeTicketDetail(overrides: Partial<TicketDetail> = {}): TicketDetail {
  const { comments = [], ...ticketOverrides } = overrides;
  return {
    ...makeTicket(ticketOverrides),
    comments,
  };
}

export function paginate<T>(results: T[], overrides: Partial<PaginatedResponse<T>> = {}): PaginatedResponse<T> {
  return {
    count: results.length,
    next: null,
    previous: null,
    results,
    ...overrides,
  };
}
