import Paper, { type PaperProps } from "@mui/material/Paper";
import { alpha } from "@mui/material/styles";
import type { ReactNode } from "react";

type ContentCardProps = {
  children: ReactNode;
} & PaperProps;

/**
 * Standard bordered surface for forms, filters, and detail sections.
 */
export function ContentCard({ children, sx, ...paperProps }: ContentCardProps) {
  return (
    <Paper
      variant="outlined"
      sx={{
        p: { xs: 2.5, md: 3 },
        boxShadow: (theme) =>
          theme.palette.mode === "light"
            ? `0 10px 28px ${alpha("#0f172a", 0.05)}`
            : `0 10px 24px ${alpha("#000000", 0.22)}`,
        ...sx,
      }}
      {...paperProps}
    >
      {children}
    </Paper>
  );
}
