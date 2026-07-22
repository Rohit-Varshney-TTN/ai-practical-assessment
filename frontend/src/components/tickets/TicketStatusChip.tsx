import Chip from "@mui/material/Chip";
import type { TicketStatus } from "@/types/ticket";
import { formatTicketStatus } from "@/utils/format";

type TicketStatusChipProps = {
  status: TicketStatus;
};

const STATUS_COLORS: Partial<
  Record<TicketStatus, "default" | "info" | "success" | "warning" | "error">
> = {
  open: "info",
  in_progress: "warning",
  resolved: "success",
  closed: "default",
  cancelled: "error",
};

export function TicketStatusChip({ status }: TicketStatusChipProps) {
  return (
    <Chip
      label={formatTicketStatus(status)}
      size="small"
      color={STATUS_COLORS[status] ?? "default"}
      variant="outlined"
    />
  );
}
