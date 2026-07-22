import Skeleton from "@mui/material/Skeleton";
import Stack from "@mui/material/Stack";

import { ContentCard } from "@/components/common/ContentCard";

export function TicketFormSkeleton() {
  return (
    <ContentCard aria-busy="true" aria-label="Loading ticket form">
      <Stack spacing={3}>
        <Skeleton variant="rounded" height={56} />
        <Skeleton variant="rounded" height={140} />
        <Skeleton variant="rounded" height={56} />
        <Skeleton variant="rounded" height={56} />
        <Stack direction={{ xs: "column", sm: "row" }} spacing={2} sx={{ justifyContent: "flex-end" }}>
          <Skeleton variant="rounded" width={100} height={36} />
          <Skeleton variant="rounded" width={140} height={36} />
        </Stack>
      </Stack>
    </ContentCard>
  );
}
