import VisibilityOutlinedIcon from "@mui/icons-material/VisibilityOutlined";
import IconButton from "@mui/material/IconButton";
import TableBody from "@mui/material/TableBody";
import TableCell from "@mui/material/TableCell";
import TableRow from "@mui/material/TableRow";
import Tooltip from "@mui/material/Tooltip";
import Typography from "@mui/material/Typography";
import { Link as RouterLink } from "react-router-dom";

import {
  DataTable,
  SortableTableHead,
  TableEmptyState,
  TableLoadingRows,
  type SortDirection,
  type SortableColumn,
} from "@/components/tables";
import { TicketPriorityChip } from "@/components/tickets/TicketPriorityChip";
import { TicketStatusChip } from "@/components/tickets/TicketStatusChip";
import { paths } from "@/routes/paths";
import type { Ticket, TicketOrderingField } from "@/types/ticket";
import { formatDateTime, formatUserName } from "@/utils/format";

type TicketColumnId = TicketOrderingField | "status" | "assignee" | "actions";

const TICKET_COLUMNS: SortableColumn<TicketColumnId>[] = [
  { id: "title", label: "Title", sortable: true },
  { id: "status", label: "Status" },
  { id: "priority", label: "Priority", sortable: true },
  { id: "assignee", label: "Assignee" },
  { id: "created_at", label: "Created", sortable: true },
  { id: "updated_at", label: "Updated", sortable: true },
  { id: "actions", label: "Actions", align: "right", width: 96 },
];

const SORTABLE_FIELDS = new Set<TicketOrderingField>([
  "title",
  "priority",
  "created_at",
  "updated_at",
]);

type TicketTableProps = {
  tickets: Ticket[];
  loading: boolean;
  orderBy: TicketOrderingField;
  order: SortDirection;
  onSort: (field: TicketOrderingField) => void;
  emptyDescription?: string;
};

export function TicketTable({
  tickets,
  loading,
  orderBy,
  order,
  onSort,
  emptyDescription = "There are no tickets to display yet.",
}: TicketTableProps) {
  const handleSort = (field: TicketColumnId) => {
    if (!SORTABLE_FIELDS.has(field as TicketOrderingField)) {
      return;
    }

    onSort(field as TicketOrderingField);
  };

  return (
    <DataTable aria-label="Tickets">
      <SortableTableHead
        columns={TICKET_COLUMNS}
        orderBy={orderBy}
        order={order}
        onSort={handleSort}
      />
      {loading ? (
        <TableLoadingRows columns={TICKET_COLUMNS.length} />
      ) : (
        <TableBody>
          {tickets.length === 0 ? (
            <TableEmptyState
              colSpan={TICKET_COLUMNS.length}
              title="No tickets found"
              description={emptyDescription}
            />
          ) : (
            tickets.map((ticket) => (
              <TableRow key={ticket.id} hover>
                <TableCell>
                  <Typography
                    variant="body2"
                    noWrap
                    sx={{ maxWidth: 280, fontWeight: 500 }}
                  >
                    {ticket.title}
                  </Typography>
                </TableCell>
                <TableCell>
                  <TicketStatusChip status={ticket.status} />
                </TableCell>
                <TableCell>
                  <TicketPriorityChip priority={ticket.priority} />
                </TableCell>
                <TableCell>
                  <Typography variant="body2" color="text.secondary">
                    {formatUserName(ticket.assigned_user)}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Typography variant="body2" color="text.secondary" noWrap>
                    {formatDateTime(ticket.created_at)}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Typography variant="body2" color="text.secondary" noWrap>
                    {formatDateTime(ticket.updated_at)}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Tooltip title="View ticket">
                    <IconButton
                      component={RouterLink}
                      to={paths.ticketDetail(ticket.id)}
                      size="small"
                      aria-label={`View ${ticket.title}`}
                    >
                      <VisibilityOutlinedIcon fontSize="small" />
                    </IconButton>
                  </Tooltip>
                </TableCell>
              </TableRow>
            ))
          )}
        </TableBody>
      )}
    </DataTable>
  );
}
