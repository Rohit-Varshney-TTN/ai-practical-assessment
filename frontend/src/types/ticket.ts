import type { UserSummary } from "@/types/user";
import type { Comment } from "@/types/comment";

export type TicketStatus =
  | "open"
  | "in_progress"
  | "resolved"
  | "closed"
  | "cancelled";

export type TicketPriority = "low" | "medium" | "high" | "critical";

/** List visibility: every ticket in the org, or only those created by the current user. */
export type TicketListScope = "all" | "mine";

export interface Ticket {
  id: string;
  title: string;
  description: string;
  priority: TicketPriority;
  status: TicketStatus;
  assigned_user: UserSummary | null;
  created_by: UserSummary;
  created_at: string;
  updated_at: string;
}

export type TicketOrderingField = "created_at" | "updated_at" | "priority" | "title";

export interface TicketListParams {
  page?: number;
  pageSize?: number;
  ordering?: string;
  scope?: TicketListScope;
  title?: string;
  description?: string;
  status?: TicketStatus;
  priority?: TicketPriority;
  assignedUser?: string;
}

export interface TicketDetail extends Ticket {
  comments: Comment[];
}
