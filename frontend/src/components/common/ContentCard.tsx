import Paper, { type PaperProps } from "@mui/material/Paper";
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
        ...sx,
      }}
      {...paperProps}
    >
      {children}
    </Paper>
  );
}
