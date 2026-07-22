import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import { DetailField } from "@/components/common/DetailField";
import { TicketPriorityChip } from "@/components/tickets/TicketPriorityChip";
import { TicketStatusChip } from "@/components/tickets/TicketStatusChip";
import type { TicketDetail } from "@/types/ticket";
import { formatDateTime, formatUserName } from "@/utils/format";

type TicketInfoCardProps = {
  ticket: TicketDetail;
};

export function TicketInfoCard({ ticket }: TicketInfoCardProps) {
  return (
    <Paper variant="outlined" sx={{ p: { xs: 2.5, md: 3 } }}>
      <Stack spacing={3}>
        <Box>
          <Typography variant="overline" color="text.secondary">
            Description
          </Typography>
          <Typography variant="body1" sx={{ mt: 1, whiteSpace: "pre-wrap" }}>
            {ticket.description}
          </Typography>
        </Box>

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
        </Box>
      </Stack>
    </Paper>
  );
}
