import type { TicketPriority, TicketStatus } from "@/types/ticket";

export const TICKET_STATUSES = [
  { value: "open", label: "Open" },
  { value: "in_progress", label: "In Progress" },
  { value: "resolved", label: "Resolved" },
  { value: "closed", label: "Closed" },
  { value: "cancelled", label: "Cancelled" },
] as const satisfies ReadonlyArray<{ value: TicketStatus; label: string }>;

export const TICKET_FILTER_PRIORITIES = [
  { value: "low", label: "Low" },
  { value: "medium", label: "Medium" },
  { value: "high", label: "High" },
  { value: "critical", label: "Critical" },
] as const satisfies ReadonlyArray<{ value: TicketPriority; label: string }>;

export const TICKET_SEARCH_DEBOUNCE_MS = 300;

export const DEFAULT_TICKET_ORDERING = "-created_at";
export const DEFAULT_TICKET_PAGE_SIZE = 25;
export const DEFAULT_TICKET_LIST_SCOPE = "all" as const;

export const TICKET_LIST_SCOPES = [
  { value: "all", label: "All tickets" },
  { value: "mine", label: "My tickets" },
] as const satisfies ReadonlyArray<{ value: "all" | "mine"; label: string }>;

export const TICKET_FILTER_QUERY_KEYS = [
  "title",
  "description",
  "status",
  "priority",
  "assigned_user",
] as const;
