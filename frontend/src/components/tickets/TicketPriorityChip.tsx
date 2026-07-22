import Chip from "@mui/material/Chip";
import type { TicketPriority } from "@/types/ticket";
import { formatTicketPriority } from "@/utils/format";

const PRIORITY_COLORS: Record<
  TicketPriority,
  "default" | "info" | "warning" | "error"
> = {
  low: "default",
  medium: "info",
  high: "warning",
  critical: "error",
};

type TicketPriorityChipProps = {
  priority: TicketPriority;
};

export function TicketPriorityChip({ priority }: TicketPriorityChipProps) {
  return (
    <Chip
      label={formatTicketPriority(priority)}
      size="small"
      color={PRIORITY_COLORS[priority]}
      sx={{ textTransform: "capitalize" }}
    />
  );
}
