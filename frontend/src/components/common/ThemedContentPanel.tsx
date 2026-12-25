import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { ReactNode } from "react";

import { themedPanelGradientSx, themedSurfacePaperSx } from "@/components/common/ThemedPageCard";

type ThemedContentPanelProps = {
  title: string;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
};

export function ThemedContentPanel({
  title,
  subtitle,
  action,
  children,
}: ThemedContentPanelProps) {
  return (
    <Paper
      variant="outlined"
      sx={[
        themedSurfacePaperSx(),
        themedPanelGradientSx(),
        { p: { xs: 1.5, md: 2 } },
      ]}
    >
      <Stack
        direction="row"
        justifyContent="space-between"
        alignItems="flex-start"
        spacing={1}
        sx={{ mb: 1.5 }}
      >
        <Stack spacing={0.25} minWidth={0}>
          <Typography variant="subtitle2" component="h2" sx={{ fontWeight: 700, letterSpacing: 0.2 }}>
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