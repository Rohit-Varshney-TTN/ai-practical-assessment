import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";
import type { ReactNode } from "react";

type EmptyStateProps = {
  title: string;
  description?: string;
  action?: ReactNode;
  align?: "left" | "center";
};

export function EmptyState({
  title,
  description,
  action,
  align = "left",
}: EmptyStateProps) {
  return (
    <Box
      sx={{
        py: align === "center" ? 3 : 1,
        textAlign: align,
      }}
    >
      <Typography
        variant={align === "center" ? "subtitle1" : "body2"}
        color={align === "center" ? "text.primary" : "text.secondary"}
        gutterBottom={Boolean(description || action)}
      >
        {title}
      </Typography>
      {description ? (
        <Typography variant="body2" color="text.secondary" sx={{ mb: action ? 2 : 0 }}>
          {description}
        </Typography>
      ) : null}
      {action}
    </Box>
  );
}
