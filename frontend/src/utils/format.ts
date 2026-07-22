import type { TicketPriority, TicketStatus } from "@/types/ticket";
import type { UserSummary } from "@/types/user";

const STATUS_LABELS: Record<TicketStatus, string> = {
  open: "Open",
  in_progress: "In Progress",
  resolved: "Resolved",
  closed: "Closed",
  cancelled: "Cancelled",
};

const PRIORITY_LABELS: Record<TicketPriority, string> = {
  low: "Low",
  medium: "Medium",
  high: "High",
  critical: "Critical",
};

export function formatTicketStatus(status: TicketStatus): string {
  return STATUS_LABELS[status];
}

export function formatTicketPriority(priority: TicketPriority): string {
  return PRIORITY_LABELS[priority];
}

export function formatUserName(user: UserSummary | null | undefined): string {
  if (!user) {
    return "Unassigned";
  }

  const fullName = `${user.first_name} ${user.last_name}`.trim();
  return fullName || user.email;
}

export function formatDateTime(value: string): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(date);
}
