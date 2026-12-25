import ConfirmationNumberOutlinedIcon from "@mui/icons-material/ConfirmationNumberOutlined";
import EditOutlinedIcon from "@mui/icons-material/EditOutlined";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { useState } from "react";
import { Link as RouterLink, useParams } from "react-router-dom";

import { BackButton } from "@/components/common/BackButton";
import { ThemedPageCard } from "@/components/common/ThemedPageCard";
import { FeedbackAlert } from "@/components/ui/FeedbackAlert";
import { CommentsSection } from "@/components/tickets/comments/CommentsSection";
import { TicketDetailSkeleton } from "@/components/tickets/TicketDetailSkeleton";
import { TicketInfoCard } from "@/components/tickets/TicketInfoCard";
import { TicketLoadErrorAlert } from "@/components/tickets/TicketLoadErrorAlert";
import { TicketPriorityChip } from "@/components/tickets/TicketPriorityChip";
import { TicketStatusChip } from "@/components/tickets/TicketStatusChip";
import { TicketStatusTransitionPanel } from "@/components/tickets/TicketStatusTransitionPanel";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { usePageNotice } from "@/hooks/usePageNotice";
import { useTicket } from "@/hooks/useTicket";
import { paths } from "@/routes/paths";
import type { TicketStatus } from "@/types/ticket";
import type { PageNotice } from "@/types/ui";
import { isTicketTerminal } from "@/types/ticketForm";
import { formatTicketStatus } from "@/utils/format";
import { formatTicketReference } from "@/utils/ticketDisplay";

export function TicketDetailPage() {
  const { ticketId } = useParams<{ ticketId: string }>();
  const { data: ticket, loading, error, reload } = useTicket(ticketId);
  const { notice, clearNotice } = usePageNotice();
  const [transitionNotice, setTransitionNotice] = useState<PageNotice | null>(null);

  const bannerNotice = transitionNotice ?? notice;

  const clearBannerNotice = () => {
    if (transitionNotice) {
      setTransitionNotice(null);
      return;
    }
    clearNotice();
  };

  const handleStatusTransitioned = (nextStatus: TicketStatus) => {
    setTransitionNotice({
      severity: "success",
      message: `Status updated to ${formatTicketStatus(nextStatus)}.`,
    });
    void reload();
  };

  useDocumentTitle(ticket?.title ?? "Ticket details");

  return (
    <Box sx={{ width: "100%" }}>
      <Stack spacing={2}>
        <BackButton to={paths.tickets} label="Back to tickets" />

        {bannerNotice ? (
          <FeedbackAlert
            severity={bannerNotice.severity}
            message={bannerNotice.message}
            onClose={clearBannerNotice}
          />
        ) : null}

        {loading ? <TicketDetailSkeleton /> : null}

        {error ? <TicketLoadErrorAlert error={error} onRetry={reload} /> : null}

        {!loading && !error && ticket ? (
          <>
            <ThemedPageCard
              icon={<ConfirmationNumberOutlinedIcon sx={{ fontSize: 20 }} />}
              title={ticket.title}
              subtitle={
                <Stack
                  direction="row"
                  spacing={0.75}
                  sx={{ alignItems: "center", flexWrap: "wrap", gap: 0.75 }}
                >
                  <Typography variant="caption" color="text.secondary" title={ticket.id}>
                    Ticket {formatTicketReference(ticket.id)}
                  </Typography>
                  <TicketStatusChip status={ticket.status} />
                  <TicketPriorityChip priority={ticket.priority} />
                </Stack>
              }
              action={
                !isTicketTerminal(ticket.status) ? (
                  <Button
                    component={RouterLink}
                    to={paths.ticketEdit(ticket.id)}
                    variant="contained"
                    size="small"
                    startIcon={<EditOutlinedIcon />}
                  >
                    Edit
                  </Button>
                ) : null
              }
            >
              <TicketStatusTransitionPanel
                ticketId={ticket.id}
                status={ticket.status}
                onTransitioned={handleStatusTransitioned}
                embedded
              />
            </ThemedPageCard>

            <TicketInfoCard ticket={ticket} />
            <CommentsSection ticketId={ticket.id} />
          </>
        ) : null}
      </Stack>
    </Box>
  );
}

export default TicketDetailPage;