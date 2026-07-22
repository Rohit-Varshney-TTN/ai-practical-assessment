import Box from "@mui/material/Box";
import type { ReactNode } from "react";

type ResponsiveMetadataGridProps = {
  children: ReactNode;
};

export function ResponsiveMetadataGrid({ children }: ResponsiveMetadataGridProps) {
  return (
    <Box
      sx={{
        display: "grid",
        gap: 2,
        gridTemplateColumns: {
          xs: "1fr",
          sm: "repeat(2, 1fr)",
          md: "repeat(3, 1fr)",
        },
      }}
    >
      {children}
    </Box>
  );
}
