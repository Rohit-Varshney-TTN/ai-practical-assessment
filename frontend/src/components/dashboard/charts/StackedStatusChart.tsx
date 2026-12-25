import Box from "@mui/material/Box";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import { STATUS_CHART_COLORS } from "@/constants/dashboard";
import type { TicketPriority, TicketStatus } from "@/types/ticket";
import { formatTicketPriority, formatTicketStatus } from "@/utils/format";

type MatrixCell = {
  priority: TicketPriority;
  status: TicketStatus;
  count: number;
};

type StackedStatusChartProps = {
  matrix: MatrixCell[];
  priorities: TicketPriority[];
};

export function StackedStatusChart({ matrix, priorities }: StackedStatusChartProps) {
  const statuses: TicketStatus[] = [
    "open",
    "in_progress",
    "resolved",
    "closed",
    "cancelled",
  ];

  const totalsByPriority = priorities.map((priority) => {
    const cells = matrix.filter((cell) => cell.priority === priority);
    const total = cells.reduce((sum, cell) => sum + cell.count, 0);
    return { priority, total, cells };
  });

  if (totalsByPriority.every((row) => row.total === 0)) {
    return (
      <Box sx={{ py: 4, textAlign: "center", color: "text.secondary" }}>
        <Typography variant="body2">No distribution data</Typography>
      </Box>
    );
  }

  return (
    <Stack spacing={2.5}>
      {totalsByPriority.map((row) => (
        <Box key={row.priority}>
          <Stack direction="row" justifyContent="space-between" sx={{ mb: 0.75 }}>
            <Typography variant="body2" sx={{ fontWeight: 600 }}>
              {formatTicketPriority(row.priority)}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {row.total} tickets
            </Typography>
          </Stack>
          <Box
            sx={{
              display: "flex",
              width: "100%",
              height: 14,
              borderRadius: 999,
              overflow: "hidden",
              bgcolor: "action.hover",
            }}
          >
            {statuses.map((status) => {
              const count =
                row.cells.find((cell) => cell.status === status)?.count ?? 0;
              if (count <= 0 || row.total <= 0) {
                return null;
              }
              const widthPct = (count / row.total) * 100;
              return (
                <Box
                  key={`${row.priority}-${status}`}
                  title={`${formatTicketStatus(status)}: ${count}`}
                  sx={{
                    width: `${widthPct}%`,
                    bgcolor: STATUS_CHART_COLORS[status],
                    minWidth: count > 0 ? 4 : 0,
                  }}
                />
              );
            })}
          </Box>
        </Box>
      ))}

      <Stack direction="row" flexWrap="wrap" gap={1.5} sx={{ pt: 1 }}>
        {statuses.map((status) => (
          <Stack key={status} direction="row" spacing={0.75} alignItems="center">
            <Box
              sx={{
                width: 8,
                height: 8,
                borderRadius: "50%",
                bgcolor: STATUS_CHART_COLORS[status],
              }}
            />
            <Typography variant="caption">{formatTicketStatus(status)}</Typography>
          </Stack>
        ))}
      </Stack>
    </Stack>
  );
}