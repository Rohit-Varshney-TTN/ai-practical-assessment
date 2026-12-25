import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { alpha } from "@mui/material/styles";

import type { TicketAnalyticsKpis } from "@/types/analytics";
import { formatDurationSeconds } from "@/utils/dashboardParams";

type KpiSummaryCardsProps = {
  kpis: TicketAnalyticsKpis;
};

type KpiItemProps = {
  label: string;
  value: string | number;
  hint?: string;
  accent: string;
  showDivider?: boolean;
};

function KpiItem({ label, value, hint, accent, showDivider }: KpiItemProps) {
  return (
    <Stack
      direction="row"
      spacing={1}
      alignItems="center"
      sx={{
        flex: 1,
        minWidth: 0,
        px: { xs: 1.25, sm: 1.5 },
        py: 1,
        borderRight: (theme) =>
          showDivider
            ? { sm: `1px solid ${theme.palette.divider}` }
            : undefined,
        borderBottom: (theme) => ({
          xs: showDivider ? `1px solid ${theme.palette.divider}` : "none",
          sm: "none",
        }),
      }}
    >
      <Box
        sx={{
          width: 3,
          alignSelf: "stretch",
          borderRadius: 1,
          bgcolor: accent,
          flexShrink: 0,
        }}
      />
      <Stack spacing={0} sx={{ minWidth: 0 }}>
        <Typography
          variant="caption"
          color="text.secondary"
          noWrap
          sx={{ fontWeight: 700, fontSize: "0.68rem", lineHeight: 1.3 }}
        >
          {label}
        </Typography>
        <Stack direction="row" spacing={0.75} alignItems="baseline" flexWrap="wrap">
          <Typography variant="h6" sx={{ fontWeight: 800, lineHeight: 1.15 }}>
            {value}
          </Typography>
          {hint ? (
            <Typography variant="caption" color="text.secondary" noWrap sx={{ fontSize: "0.68rem" }}>
              {hint}
            </Typography>
          ) : null}
        </Stack>
      </Stack>
    </Stack>
  );
}

export function KpiSummaryCards({ kpis }: KpiSummaryCardsProps) {
  const avgHint = `Avg ${formatDurationSeconds(kpis.avg_resolution_seconds)}`;

  const items: Omit<KpiItemProps, "showDivider">[] = [
    { label: "Total", value: kpis.total_tickets, accent: "#26c6da" },
    { label: "Open / active", value: kpis.open_in_progress, accent: "#ffb74d" },
    { label: "Resolved", value: kpis.resolved_closed, accent: "#66bb6a" },
    { label: "High / critical", value: kpis.high_critical, hint: avgHint, accent: "#ef5350" },
  ];

  return (
    <Paper
      variant="outlined"
      sx={{
        display: "flex",
        flexDirection: { xs: "column", sm: "row" },
        overflow: "hidden",
        boxShadow: (theme) =>
          theme.palette.mode === "light"
            ? `0 6px 16px ${alpha("#0f172a", 0.05)}`
            : `0 6px 14px ${alpha("#000000", 0.22)}`,
      }}
    >
      {items.map((item, index) => (
        <KpiItem key={item.label} {...item} showDivider={index < items.length - 1} />
      ))}
    </Paper>
  );
}