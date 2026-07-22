import Skeleton from "@mui/material/Skeleton";
import Stack from "@mui/material/Stack";

import { ContentCard } from "@/components/common/ContentCard";
import { ResponsiveMetadataGrid } from "@/components/common/ResponsiveMetadataGrid";

export function TicketDetailSkeleton() {
  return (
    <Stack spacing={3} aria-busy="true" aria-label="Loading ticket details">
      <Skeleton variant="text" width="60%" height={48} />
      <ContentCard>
        <Stack spacing={2}>
          <Skeleton variant="text" width="30%" />
          <Skeleton variant="rounded" height={120} />
          <ResponsiveMetadataGrid>
            {Array.from({ length: 6 }, (_, index) => (
              <Stack key={index} spacing={1}>
                <Skeleton variant="text" width="40%" />
                <Skeleton variant="text" width="70%" />
              </Stack>
            ))}
          </ResponsiveMetadataGrid>
        </Stack>
      </ContentCard>
      <ContentCard>
        <Skeleton variant="text" width="25%" />
        <Skeleton variant="rounded" height={80} sx={{ mt: 2 }} />
      </ContentCard>
    </Stack>
  );
}
