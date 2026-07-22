import EditOutlinedIcon from "@mui/icons-material/EditOutlined";
import Button from "@mui/material/Button";
import { Link as RouterLink, useParams } from "react-router-dom";

import { BackButton } from "@/components/common/BackButton";
import { PageHeader } from "@/components/common/PageHeader";
import { PageStack } from "@/components/common/PageStack";
import { FeedbackAlert } from "@/components/ui/FeedbackAlert";
import { CommentsSection } from "@/components/tickets/comments/CommentsSection";
import { StatusHistoryPlaceholder } from "@/components/tickets/StatusHistoryPlaceholder";
import { TicketDetailSkeleton } from "@/components/tickets/TicketDetailSkeleton";
import { TicketInfoCard } from "@/components/tickets/TicketInfoCard";
import { TicketLoadErrorAlert } from "@/components/tickets/TicketLoadErrorAlert";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { usePageNotice } from "@/hooks/usePageNotice";
import { useTicket } from "@/hooks/useTicket";
import { paths } from "@/routes/paths";
import { isTicketTerminal } from "@/types/ticketForm";

export function TicketDetailPage() {
  const { ticketId } = useParams<{ ticketId: string }>();
  const { data: ticket, loading, error, reload } = useTicket(ticketId);
  const { notice, clearNotice } = usePageNotice();

  useDocumentTitle(ticket?.title ?? "Ticket details");

  return (
    <PageStack>
      <BackButton to={paths.tickets} label="Back to tickets" />

      {notice ? (
        <FeedbackAlert
          severity={notice.severity}
          message={notice.message}
          onClose={clearNotice}
        />
      ) : null}

      {loading ? <TicketDetailSkeleton /> : null}

      {error ? <TicketLoadErrorAlert error={error} onRetry={reload} /> : null}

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
    </PageStack>
  );
}

export default TicketDetailPage;
