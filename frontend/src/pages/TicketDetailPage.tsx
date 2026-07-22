import ArrowBackOutlinedIcon from "@mui/icons-material/ArrowBackOutlined";
import EditOutlinedIcon from "@mui/icons-material/EditOutlined";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import { Link as RouterLink, useParams } from "react-router-dom";

import { PageHeader } from "@/components/common/PageHeader";
import { RequestErrorAlert } from "@/components/ui/RequestErrorAlert";
import { CommentsSection } from "@/components/tickets/comments/CommentsSection";
import { StatusHistoryPlaceholder } from "@/components/tickets/StatusHistoryPlaceholder";
import { TicketDetailSkeleton } from "@/components/tickets/TicketDetailSkeleton";
import { TicketInfoCard } from "@/components/tickets/TicketInfoCard";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { useTicket } from "@/hooks/useTicket";
import { paths } from "@/routes/paths";
import { isTicketTerminal } from "@/types/ticketForm";

export function TicketDetailPage() {
  const { ticketId } = useParams<{ ticketId: string }>();
  const { data: ticket, loading, error, reload } = useTicket(ticketId);

  useDocumentTitle(ticket?.title ?? "Ticket details");

  return (
    <Stack spacing={3}>
      <Button
        component={RouterLink}
        to={paths.tickets}
        startIcon={<ArrowBackOutlinedIcon />}
        sx={{ alignSelf: "flex-start" }}
      >
        Back to tickets
      </Button>

      {loading ? <TicketDetailSkeleton /> : null}

      {error ? (
        <RequestErrorAlert
          error={error}
          onRetry={reload}
          title={
            error.status === 404 ? "Ticket not found" : "Unable to load ticket"
          }
          message={
            error.status === 404
              ? "The ticket you requested does not exist or may have been removed."
              : undefined
          }
        />
      ) : null}

      {!loading && !error && ticket ? (
        <>
          <PageHeader
            title={ticket.title}
            subtitle={`Ticket #${ticket.id}`}
            action={
              !isTicketTerminal(ticket.status) ? (
                <Button
                  component={RouterLink}
                  to={paths.ticketEdit(ticket.id)}
                  variant="outlined"
                  startIcon={<EditOutlinedIcon />}
                >
                  Edit
                </Button>
              ) : null
            }
          />
          <TicketInfoCard ticket={ticket} />
          <CommentsSection ticketId={ticket.id} />
          <StatusHistoryPlaceholder />
        </>
      ) : null}
    </Stack>
  );
}

export default TicketDetailPage;
