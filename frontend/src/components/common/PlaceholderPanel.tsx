import Paper from "@mui/material/Paper";
import Typography from "@mui/material/Typography";
import type { ReactNode } from "react";

type PlaceholderPanelProps = {
  title: string;
  description?: string;
  children?: ReactNode;
};

/**
 * Reusable placeholder surface for pages and sections under development.
 */
export function PlaceholderPanel({
  title,
  description,
  children,
}: PlaceholderPanelProps) {
  return (
    <Paper
      elevation={0}
      sx={{
        p: { xs: 3, md: 4 },
        border: 1,
        borderColor: "divider",
      }}
    >
      <Typography variant="h4" component="h1" gutterBottom>
        {title}
      </Typography>
      {description ? (
        <Typography variant="body1" color="text.secondary" sx={{ mb: children ? 2 : 0 }}>
          {description}
        </Typography>
      ) : null}
      {children}
    </Paper>
  );
}
