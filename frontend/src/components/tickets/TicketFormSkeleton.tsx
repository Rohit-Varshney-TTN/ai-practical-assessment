import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Skeleton from "@mui/material/Skeleton";
import Stack from "@mui/material/Stack";

import { themedSurfacePaperSx } from "@/components/common/ThemedPageCard";

export function TicketFormSkeleton() {
  return (
    <Paper variant="outlined" sx={themedSurfacePaperSx()} aria-busy="true" aria-label="Loading ticket form">
      <Box sx={{ px: { xs: 1.5, md: 2 }, py: { xs: 1.25, md: 1.5 } }}>
        <Skeleton variant="text" width="40%" height={28} />
        <Skeleton variant="text" width="55%" sx={{ mt: 0.5 }} />
      </Box>
      <Box sx={{ px: { xs: 1.5, md: 2 }, py: { xs: 1.25, md: 1.5 } }}>
        <Stack spacing={2.5}>
          <Skeleton variant="rounded" height={40} />
          <Skeleton variant="rounded" height={120} />
          <Stack direction={{ xs: "column", sm: "row" }} spacing={2}>
            <Skeleton variant="rounded" height={40} sx={{ flex: 1 }} />
            <Skeleton variant="rounded" height={40} sx={{ flex: 1 }} />
          </Stack>
          <Stack direction={{ xs: "column-reverse", sm: "row" }} spacing={1.5} sx={{ justifyContent: "flex-end" }}>
            <Skeleton variant="rounded" width={96} height={36} />
            <Skeleton variant="rounded" width={128} height={36} />
          </Stack>
        </Stack>
      </Box>
    </Paper>
  );
}