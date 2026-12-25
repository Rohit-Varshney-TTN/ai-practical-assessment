import ArrowForwardIcon from "@mui/icons-material/ArrowForward";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import Table from "@mui/material/Table";
import TableBody from "@mui/material/TableBody";
import TableCell from "@mui/material/TableCell";
import TableHead from "@mui/material/TableHead";
import TableRow from "@mui/material/TableRow";
import Typography from "@mui/material/Typography";
import { Link as RouterLink } from "react-router-dom";

import { TicketPriorityChip } from "@/components/tickets/TicketPriorityChip";
import { TicketStatusChip } from "@/components/tickets/TicketStatusChip";
import { paths } from "@/routes/paths";
import type { Ticket } from "@/types/ticket";
import { formatDateTime } from "@/utils/format";

type UrgentTicketsTableProps = {
  tickets: Ticket[];
};

export function UrgentTicketsTable({ tickets }: UrgentTicketsTableProps) {
  if (tickets.length === 0) {
    return (
      <Stack sx={{ py: 4, alignItems: "center", color: "text.secondary" }}>
        <Typography variant="body2">No urgent tickets for the current filters.</Typography>
      </Stack>
    );
  }

  return (
    <Table size="small" aria-label="Urgent and recent tickets">
      <TableHead>
        <TableRow>
          <TableCell>Ticket</TableCell>
          <TableCell sx={{ display: { xs: "none", md: "table-cell" } }}>Assignee</TableCell>
          <TableCell>Priority</TableCell>
          <TableCell>Status</TableCell>
          <TableCell sx={{ display: { xs: "none", sm: "table-cell" } }}>Created</TableCell>
          <TableCell align="right"> </TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {tickets.map((ticket) => (
          <TableRow key={ticket.id} hover>
            <TableCell sx={{ maxWidth: 220 }}>
              <Typography variant="body2" noWrap title={ticket.title}>
                {ticket.title}
              </Typography>
              <Typography variant="caption" color="text.secondary" noWrap>
                #{ticket.id.slice(0, 8)}
              </Typography>
            </TableCell>
            <TableCell sx={{ display: { xs: "none", md: "table-cell" } }}>
              <Typography variant="body2" color="text.secondary" noWrap>
                {ticket.assigned_user
                  ? `${ticket.assigned_user.first_name} ${ticket.assigned_user.last_name}`.trim()
                  : "Unassigned"}
              </Typography>
            </TableCell>
            <TableCell>
              <TicketPriorityChip priority={ticket.priority} />
            </TableCell>
            <TableCell>
              <TicketStatusChip status={ticket.status} />
            </TableCell>
            <TableCell sx={{ display: { xs: "none", sm: "table-cell" } }}>
              <Typography variant="caption" color="text.secondary">
                {formatDateTime(ticket.created_at)}
              </Typography>
            </TableCell>
            <TableCell align="right">
              <Button
                component={RouterLink}
                to={paths.ticketDetail(ticket.id)}
                size="small"
                endIcon={<ArrowForwardIcon />}
              >
                View
              </Button>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}