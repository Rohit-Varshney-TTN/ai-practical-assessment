import type { TicketPriority } from "@/types/ticket";

export type TicketFormValues = {
  title: string;
  description: string;
  priority: TicketPriority;
  /** Empty string represents an unassigned ticket. */
  assignedUserId: string;
};

export const defaultTicketFormValues: TicketFormValues = {
  title: "",
  description: "",
  priority: "medium",
  assignedUserId: "",
};

export type CreateTicketPayload = {
  title: string;
  description: string;
  priority: TicketPriority;
  assigned_user_id?: string | null;
};

export type UpdateTicketPayload = {
  title: string;
  description: string;
  priority: TicketPriority;
  assigned_user_id: string | null;
};

export function toCreateTicketPayload(values: TicketFormValues): CreateTicketPayload {
  return {
    title: values.title.trim(),
    description: values.description.trim(),
    priority: values.priority,
    assigned_user_id: values.assignedUserId || null,
  };
}

export function toUpdateTicketPayload(values: TicketFormValues): UpdateTicketPayload {
  return {
    title: values.title.trim(),
    description: values.description.trim(),
    priority: values.priority,
    assigned_user_id: values.assignedUserId || null,
  };
}

export function ticketToFormValues(ticket: {
  title: string;
  description: string;
  priority: TicketPriority;
  assigned_user: { id: string } | null;
}): TicketFormValues {
  return {
    title: ticket.title,
    description: ticket.description,
    priority: ticket.priority,
    assignedUserId: ticket.assigned_user?.id ?? "",
  };
}

export function isTicketTerminal(status: string): boolean {
  return status === "closed" || status === "cancelled";
}
