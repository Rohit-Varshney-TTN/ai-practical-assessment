import Box from "@mui/material/Box";
import Link from "@mui/material/Link";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { Link as RouterLink } from "react-router-dom";

import { TicketPriorityChip } from "@/components/tickets/TicketPriorityChip";
import { TicketStatusChip } from "@/components/tickets/TicketStatusChip";
import { paths } from "@/routes/paths";
import type { TicketPriority, TicketStatus } from "@/types/ticket";
import {
  mapPriorityToken,
  mapStatusToken,
  type ParsedAssistantTicket,
} from "@/utils/parseAssistantTicketList";

type AssistantTicketResultCardsProps = {
  intro?: string;
  tickets: ParsedAssistantTicket[];
};

const KNOWN_STATUSES: TicketStatus[] = [
  "open",
  "in_progress",
  "resolved",
  "closed",
  "cancelled",
];

const KNOWN_PRIORITIES: TicketPriority[] = ["low", "medium", "high", "critical"];

function asStatus(value: string): TicketStatus {
  const token = mapStatusToken(value) as TicketStatus;
  return KNOWN_STATUSES.includes(token) ? token : "open";
}

function asPriority(value: string): TicketPriority {
  const token = mapPriorityToken(value) as TicketPriority;
  return KNOWN_PRIORITIES.includes(token) ? token : "medium";
}

export function AssistantTicketResultCards({ intro, tickets }: AssistantTicketResultCardsProps) {
  return (
    <Stack spacing={1.25} sx={{ width: "100%" }}>
      {intro ? (
        <Typography variant="body2" color="text.secondary">
          {intro}
        </Typography>
      ) : null}
      {tickets.map((ticket, index) => (
        <Paper
          key={`${ticket.ticketId ?? ticket.title}-${index}`}
          variant="outlined"
          sx={{
            p: 1.5,
            borderRadius: 2.5,
            bgcolor: "background.paper",
            transition: "box-shadow 0.2s",
            "&:hover": { boxShadow: 2 },
          }}
        >
          <Stack direction="row" alignItems="flex-start" justifyContent="space-between" gap={1}>
            <Box sx={{ minWidth: 0, flex: 1 }}>
              <Typography variant="subtitle2" fontWeight={700} sx={{ mb: 0.75, lineHeight: 1.3 }}>
                {ticket.title}
              </Typography>
              <Stack direction="row" flexWrap="wrap" gap={0.5}>
                <TicketStatusChip status={asStatus(ticket.status)} />
                <TicketPriorityChip priority={asPriority(ticket.priority)} />
              </Stack>
              {ticket.assignee ? (
                <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.75 }}>
                  Assignee: {ticket.assignee}
                </Typography>
              ) : null}
            </Box>
            {ticket.ticketId ? (
              <Link
                component={RouterLink}
                to={paths.ticketDetail(ticket.ticketId)}
                variant="caption"
                sx={{ flexShrink: 0, fontWeight: 600 }}
              >
                View
              </Link>
            ) : null}
          </Stack>
        </Paper>
      ))}
    </Stack>
  );
}