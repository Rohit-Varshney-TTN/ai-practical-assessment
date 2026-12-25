import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Skeleton from "@mui/material/Skeleton";
import Stack from "@mui/material/Stack";

import { ThemedContentPanel } from "@/components/common/ThemedContentPanel";
import { themedSurfacePaperSx } from "@/components/common/ThemedPageCard";
import { ResponsiveMetadataGrid } from "@/components/common/ResponsiveMetadataGrid";

export function TicketDetailSkeleton() {
  return (
    <Stack spacing={2} aria-busy="true" aria-label="Loading ticket details">
      <Paper variant="outlined" sx={themedSurfacePaperSx()}>
        <Box sx={{ px: { xs: 1.5, md: 2 }, py: { xs: 1.25, md: 1.5 } }}>
          <Skeleton variant="text" width="75%" height={28} />
          <Skeleton variant="text" width="40%" sx={{ mt: 1 }} />
        </Box>
        <Box sx={{ px: { xs: 1.5, md: 2 }, py: 1.25 }}>
          <Skeleton variant="rounded" height={40} />
        </Box>
      </Paper>

      <ThemedContentPanel title="Details">
        <Stack spacing={2}>
          <Skeleton variant="rounded" height={72} />
          <ResponsiveMetadataGrid>
            {Array.from({ length: 5 }, (_, index) => (
              <Stack key={index} spacing={1}>
                <Skeleton variant="text" width="40%" />
                <Skeleton variant="text" width="70%" />
              </Stack>
            ))}
          </ResponsiveMetadataGrid>
        </Stack>
      </ThemedContentPanel>

      <ThemedContentPanel title="Comments">
        <Skeleton variant="rounded" height={100} />
      </ThemedContentPanel>
    </Stack>
  );
}