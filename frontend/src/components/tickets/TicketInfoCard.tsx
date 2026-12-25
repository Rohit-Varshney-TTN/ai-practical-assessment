import Box from "@mui/material/Box";
import Divider from "@mui/material/Divider";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import { ThemedContentPanel } from "@/components/common/ThemedContentPanel";
import { DetailField } from "@/components/common/DetailField";
import { ResponsiveMetadataGrid } from "@/components/common/ResponsiveMetadataGrid";
import { TicketPriorityChip } from "@/components/tickets/TicketPriorityChip";
import type { TicketDetail } from "@/types/ticket";
import { formatDateTime, formatUserName } from "@/utils/format";

type TicketInfoCardProps = {
  ticket: TicketDetail;
};

export function TicketInfoCard({ ticket }: TicketInfoCardProps) {
  return (
    <ThemedContentPanel title="Details" subtitle="Description and ownership">
      <Stack spacing={2}>
        <Box>
          <Typography
            variant="body1"
            sx={{
              whiteSpace: "pre-wrap",
              lineHeight: 1.65,
              color: "text.primary",
            }}
          >
            {ticket.description}
          </Typography>
        </Box>

        <Divider />

        <ResponsiveMetadataGrid>
          <DetailField
            label="Priority"
            value={<TicketPriorityChip priority={ticket.priority} />}
          />
          <DetailField label="Assignee" value={formatUserName(ticket.assigned_user)} />
          <DetailField label="Created by" value={formatUserName(ticket.created_by)} />
          <DetailField label="Created" value={formatDateTime(ticket.created_at)} />
          <DetailField label="Last updated" value={formatDateTime(ticket.updated_at)} />
        </ResponsiveMetadataGrid>
      </Stack>
    </ThemedContentPanel>
  );
}