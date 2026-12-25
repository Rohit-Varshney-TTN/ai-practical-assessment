import CalendarMonthOutlinedIcon from "@mui/icons-material/CalendarMonthOutlined";
import InsightsOutlinedIcon from "@mui/icons-material/InsightsOutlined";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import { ThemedPageCard } from "@/components/common/ThemedPageCard";
import { DashboardFilters } from "@/components/dashboard/DashboardFilters";
import type { DateRangePreset } from "@/types/analytics";
import type { TicketPriority, TicketStatus } from "@/types/ticket";

type DashboardFilterCardProps = {
  preset: DateRangePreset;
  startDate: string;
  endDate: string;
  statuses: TicketStatus[];
  priorities: TicketPriority[];
  onPresetChange: (preset: DateRangePreset) => void;
  onCustomRangeChange: (field: "start" | "end", value: string) => void;
  onToggleStatus: (status: TicketStatus) => void;
  onTogglePriority: (priority: TicketPriority) => void;
  onClearFilters: () => void;
};

function formatRangeHeading(startDate: string, endDate: string): string {
  const start = new Date(`${startDate}T00:00:00`);
  const end = new Date(`${endDate}T00:00:00`);
  if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime())) {
    return `${startDate} → ${endDate}`;
  }

  const sameYear = start.getFullYear() === end.getFullYear();
  const optsShort: Intl.DateTimeFormatOptions = { month: "short", day: "numeric" };
  const optsWithYear: Intl.DateTimeFormatOptions = { ...optsShort, year: "numeric" };

  const fmt = new Intl.DateTimeFormat(undefined, optsShort);
  const fmtFull = new Intl.DateTimeFormat(undefined, optsWithYear);

  if (startDate === endDate) {
    return fmtFull.format(start);
  }

  const startLabel = sameYear ? fmt.format(start) : fmtFull.format(start);
  const endLabel = fmtFull.format(end);
  return `${startLabel} – ${endLabel}`;
}

export function DashboardFilterCard(props: DashboardFilterCardProps) {
  const { startDate, endDate } = props;
  const rangeLabel = formatRangeHeading(startDate, endDate);

  return (
    <ThemedPageCard
      icon={<InsightsOutlinedIcon sx={{ fontSize: 20 }} />}
      title="Operations dashboard"
      subtitle={
        <Stack direction="row" spacing={0.5} alignItems="center">
          <CalendarMonthOutlinedIcon sx={{ fontSize: 14, color: "text.secondary" }} />
          <Typography variant="caption" color="text.secondary" noWrap>
            Created {rangeLabel}
          </Typography>
        </Stack>
      }
    >
      <DashboardFilters {...props} />
    </ThemedPageCard>
  );
}