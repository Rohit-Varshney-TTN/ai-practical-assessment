import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { alpha, type SxProps, type Theme } from "@mui/material/styles";
import type { ReactNode } from "react";

export function themedSurfacePaperSx(): SxProps<Theme> {
  return {
    overflow: "hidden",
    borderColor: (theme) =>
      theme.palette.mode === "light"
        ? alpha(theme.palette.primary.main, 0.22)
        : alpha(theme.palette.primary.light, 0.28),
    boxShadow: (theme) =>
      theme.palette.mode === "light"
        ? `0 8px 24px ${alpha("#0f172a", 0.06)}`
        : `0 10px 28px ${alpha("#000000", 0.35)}`,
  };
}

export function themedPanelGradientSx(): SxProps<Theme> {
  return {
    background: (theme) =>
      theme.palette.mode === "dark"
        ? `linear-gradient(145deg, ${alpha(theme.palette.primary.light, 0.08)} 0%, ${theme.palette.background.paper} 42%)`
        : `linear-gradient(145deg, ${alpha(theme.palette.primary.main, 0.06)} 0%, ${theme.palette.background.paper} 45%)`,
  };
}

type ThemedPageCardProps = {
  icon: ReactNode;
  title: string;
  subtitle?: ReactNode;
  action?: ReactNode;
  children: ReactNode;
  bodySx?: SxProps<Theme>;
};

export function ThemedPageCard({
  icon,
  title,
  subtitle,
  action,
  children,
  bodySx,
}: ThemedPageCardProps) {
  return (
    <Paper variant="outlined" sx={themedSurfacePaperSx()}>
      <Box
        sx={{
          px: { xs: 1.5, md: 2 },
          py: { xs: 1.25, md: 1.5 },
          display: "flex",
          flexDirection: { xs: "column", sm: "row" },
          alignItems: { xs: "flex-start", sm: "center" },
          justifyContent: "space-between",
          gap: 1.25,
          background: (theme) =>
            theme.palette.mode === "dark"
              ? `linear-gradient(120deg, ${alpha(theme.palette.primary.main, 0.35)} 0%, ${alpha(
                  theme.palette.primary.dark,
                  0.15,
                )} 55%, ${theme.palette.background.paper} 100%)`
              : `linear-gradient(120deg, ${alpha(theme.palette.primary.main, 0.14)} 0%, ${alpha(
                  theme.palette.primary.light,
                  0.08,
                )} 50%, ${theme.palette.background.paper} 100%)`,
          borderBottom: 1,
          borderColor: "divider",
        }}
      >
        <Stack direction="row" spacing={1.25} alignItems="center" minWidth={0}>
          <Box
            sx={{
              width: 36,
              height: 36,
              borderRadius: 2,
              display: "grid",
              placeItems: "center",
              flexShrink: 0,
              color: "primary.main",
              bgcolor: (theme) =>
                theme.palette.mode === "light"
                  ? alpha(theme.palette.primary.main, 0.12)
                  : alpha(theme.palette.primary.light, 0.16),
              border: 1,
              borderColor: (theme) => alpha(theme.palette.primary.main, 0.2),
            }}
          >
            {icon}
          </Box>
          <Box minWidth={0}>
            <Typography variant="subtitle1" component="h1" sx={{ fontWeight: 800, lineHeight: 1.2 }}>
              {title}
            </Typography>
            {subtitle ? (
              <Box sx={{ mt: 0.25 }}>
                {typeof subtitle === "string" ? (
                  <Typography variant="caption" color="text.secondary">
                    {subtitle}
                  </Typography>
                ) : (
                  subtitle
                )}
              </Box>
            ) : null}
          </Box>
        </Stack>
        {action ? <Box sx={{ flexShrink: 0 }}>{action}</Box> : null}
      </Box>

      <Box
        sx={[
          {
            px: { xs: 1.5, md: 2 },
            py: { xs: 1.15, md: 1.35 },
            bgcolor: (theme) =>
              theme.palette.mode === "light"
                ? alpha(theme.palette.grey[100], 0.65)
                : alpha(theme.palette.common.black, 0.22),
          },
          ...(bodySx ? [bodySx] : []),
        ]}
      >
        {children}
      </Box>
    </Paper>
  );
}