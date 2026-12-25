import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { alpha } from "@mui/material/styles";
import type { ReactNode } from "react";

type DashboardPanelProps = {
  title: string;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
};

export function DashboardPanel({ title, subtitle, action, children }: DashboardPanelProps) {
  return (
    <Paper
      variant="outlined"
      sx={{
        p: { xs: 2, md: 2.5 },
        height: "100%",
        borderColor: "divider",
        background: (theme) =>
          theme.palette.mode === "dark"
            ? `linear-gradient(145deg, ${alpha(theme.palette.primary.light, 0.08)} 0%, ${theme.palette.background.paper} 42%)`
            : `linear-gradient(145deg, ${alpha(theme.palette.primary.main, 0.06)} 0%, ${theme.palette.background.paper} 45%)`,
        boxShadow: (theme) =>
          theme.palette.mode === "light"
            ? `0 12px 32px ${alpha("#0f172a", 0.06)}`
            : `0 12px 28px ${alpha("#000000", 0.28)}`,
      }}
    >
      <Stack direction="row" justifyContent="space-between" alignItems="flex-start" sx={{ mb: 2 }}>
        <Stack spacing={0.25}>
          <Typography variant="subtitle1" sx={{ fontWeight: 700, letterSpacing: 0.2 }}>
            {title}
          </Typography>
          {subtitle ? (
            <Typography variant="caption" color="text.secondary">
              {subtitle}
            </Typography>
          ) : null}
        </Stack>
        {action}
      </Stack>
      {children}
    </Paper>
  );
}