import type { TicketStatus } from "@/types/ticket";

/** Mirrors `backend/apps/tickets/services/workflow.py` ALLOWED_TRANSITIONS. */
export const TICKET_STATUS_TRANSITIONS: Record<TicketStatus, readonly TicketStatus[]> = {
  open: ["in_progress", "cancelled"],
  in_progress: ["resolved", "cancelled"],
  resolved: ["closed"],
  closed: [],
  cancelled: [],
};

export function getAllowedTicketTransitions(status: TicketStatus): TicketStatus[] {
  return [...TICKET_STATUS_TRANSITIONS[status]];
}

export function isTicketTransitionAllowed(
  fromStatus: TicketStatus,
  toStatus: TicketStatus,
): boolean {
  return TICKET_STATUS_TRANSITIONS[fromStatus].includes(toStatus);
}

type TransitionActionMeta = {
  label: string;
  confirm?: {
    title: string;
    description: string;
    confirmLabel: string;
    confirmColor: "primary" | "error" | "warning";
  };
  buttonVariant: "contained" | "outlined";
  buttonColor: "primary" | "error" | "warning" | "inherit";
};

export function getTicketTransitionAction(
  fromStatus: TicketStatus,
  toStatus: TicketStatus,
): TransitionActionMeta {
  if (fromStatus === "open" && toStatus === "in_progress") {
    return {
      label: "Start progress",
      buttonVariant: "contained",
      buttonColor: "primary",
    };
  }
  if (fromStatus === "in_progress" && toStatus === "resolved") {
    return {
      label: "Mark resolved",
      buttonVariant: "contained",
      buttonColor: "primary",
    };
  }
  if (toStatus === "resolved") {
    return {
      label: "Mark resolved",
      buttonVariant: "contained",
      buttonColor: "primary",
    };
  }
  if (toStatus === "closed") {
    return {
      label: "Close ticket",
      buttonVariant: "contained",
      buttonColor: "warning",
      confirm: {
        title: "Close this ticket?",
        description:
          "The ticket will be marked closed and becomes read-only. You can still view it and add comments.",
        confirmLabel: "Close ticket",
        confirmColor: "warning",
      },
    };
  }
  if (toStatus === "cancelled") {
    return {
      label: "Cancel ticket",
      buttonVariant: "outlined",
      buttonColor: "error",
      confirm: {
        title: "Cancel this ticket?",
        description:
          "Cancelled tickets cannot be edited or moved to another status. This action is intended for work that will not be completed.",
        confirmLabel: "Cancel ticket",
        confirmColor: "error",
      },
    };
  }

  return {
    label: toStatus.replaceAll("_", " "),
    buttonVariant: "outlined",
    buttonColor: "inherit",
  };
}