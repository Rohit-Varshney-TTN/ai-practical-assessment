import Box from "@mui/material/Box";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import { ContentCard } from "@/components/common/ContentCard";
import { DetailField } from "@/components/common/DetailField";
import { ResponsiveMetadataGrid } from "@/components/common/ResponsiveMetadataGrid";
import { TicketPriorityChip } from "@/components/tickets/TicketPriorityChip";
import { TicketStatusChip } from "@/components/tickets/TicketStatusChip";
import type { TicketDetail } from "@/types/ticket";
import { formatDateTime, formatUserName } from "@/utils/format";

type TicketInfoCardProps = {
  ticket: TicketDetail;
};

export function TicketInfoCard({ ticket }: TicketInfoCardProps) {
  return (
    <ContentCard>
      <Stack spacing={3}>
        <Box>
          <Typography variant="overline" color="text.secondary">
            Description
          </Typography>
          <Typography variant="body1" sx={{ mt: 1, whiteSpace: "pre-wrap" }}>
            {ticket.description}
          </Typography>
        </Box>

        <ResponsiveMetadataGrid>
          <DetailField label="Status" value={<TicketStatusChip status={ticket.status} />} />
          <DetailField
            label="Priority"
            value={<TicketPriorityChip priority={ticket.priority} />}
          />
          <DetailField
            label="Assignee"
            value={formatUserName(ticket.assigned_user)}
          />
          <DetailField
            label="Created by"
            value={formatUserName(ticket.created_by)}
          />
          <DetailField
            label="Created date"
            value={formatDateTime(ticket.created_at)}
          />
          <DetailField
            label="Updated date"
            value={formatDateTime(ticket.updated_at)}
          />
        </ResponsiveMetadataGrid>
      </Stack>
    </ContentCard>
  );
}
