import type { TicketPriority, TicketStatus } from "@/types/ticket";
import type { DateRangePreset } from "@/types/analytics";

export const DATE_RANGE_PRESETS: ReadonlyArray<{
  value: DateRangePreset;
  label: string;
  days?: number;
}> = [
  { value: "today", label: "Today", days: 0 },
  { value: "7d", label: "7D", days: 6 },
  { value: "30d", label: "30D", days: 29 },
  { value: "90d", label: "90D", days: 89 },
  { value: "custom", label: "Custom" },
];

export const STATUS_CHART_COLORS: Record<TicketStatus, string> = {
  open: "#26c6da",
  in_progress: "#ffb74d",
  resolved: "#66bb6a",
  closed: "#78909c",
  cancelled: "#ef5350",
};

export const PRIORITY_CHART_COLORS: Record<TicketPriority, string> = {
  low: "#90a4ae",
  medium: "#42a5f5",
  high: "#ffa726",
  critical: "#ef5350",
};

export const CHART_ACCENT = {
  created: "#26c6da",
  resolved: "#00897b",
  grid: "rgba(128, 128, 128, 0.15)",
};