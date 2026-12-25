import EditOutlinedIcon from "@mui/icons-material/EditOutlined";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { BackButton } from "@/components/common/BackButton";
import { ThemedPageCard } from "@/components/common/ThemedPageCard";
import { TicketForm } from "@/components/tickets/TicketForm";
import { TicketFormSkeleton } from "@/components/tickets/TicketFormSkeleton";
import { TicketLoadErrorAlert } from "@/components/tickets/TicketLoadErrorAlert";
import { TicketPriorityChip } from "@/components/tickets/TicketPriorityChip";
import { TicketStatusChip } from "@/components/tickets/TicketStatusChip";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { useTicket } from "@/hooks/useTicket";
import { useUsers } from "@/hooks/useUsers";
import { paths } from "@/routes/paths";
import { updateTicket } from "@/services/tickets";
import type { PageLocationState } from "@/types/ui";
import type { TicketFormValues } from "@/types/ticketForm";
import { isTicketTerminal, ticketToFormValues, toUpdateTicketPayload } from "@/types/ticketForm";
import { toApiError } from "@/utils/apiError";
import { formatTicketStatus } from "@/utils/format";
import { formatTicketReference } from "@/utils/ticketDisplay";

export function TicketEditPage() {
  const { ticketId } = useParams<{ ticketId: string }>();
  const navigate = useNavigate();
  const { data: ticket, loading, error, reload } = useTicket(ticketId);
  const { data: users, loading: usersLoading, error: usersError } = useUsers();
  const [submitting, setSubmitting] = useState(false);
  const [serverError, setServerError] = useState<ReturnType<typeof toApiError> | null>(null);

  useDocumentTitle(ticket ? `Edit: ${ticket.title}` : "Edit ticket");

  const defaultValues = useMemo(
    () => (ticket ? ticketToFormValues(ticket) : undefined),
    [ticket],
  );

  const assigneeOptions = useMemo(() => {
    if (!ticket?.assigned_user) {
      return users;
    }

    const assigneeInList = users.some((user) => user.id === ticket.assigned_user?.id);
    if (assigneeInList) {
      return users;
    }

    return [...users, ticket.assigned_user];
  }, [ticket, users]);

  const handleSubmit = async (values: TicketFormValues) => {
    if (!ticketId) {
      return;
    }

    setSubmitting(true);
    setServerError(null);

    try {
      await updateTicket(ticketId, toUpdateTicketPayload(values));
      const state: PageLocationState = {
        pageNotice: {
          severity: "success",
          message: "Ticket updated successfully.",
        },
      };
      navigate(paths.ticketDetail(ticketId), { state });
    } catch (error) {
      setServerError(toApiError(error, "Unable to update ticket."));
    } finally {
      setSubmitting(false);
    }
  };

  const backPath = ticketId ? paths.ticketDetail(ticketId) : paths.tickets;

  return (
    <Box sx={{ width: "100%" }}>
      <Stack spacing={2}>
        <BackButton to={backPath} label="Back to ticket" />

        {loading ? <TicketFormSkeleton /> : null}

        {error ? <TicketLoadErrorAlert error={error} onRetry={reload} /> : null}

        {!loading && !error && ticket ? (
          <ThemedPageCard
            icon={<EditOutlinedIcon sx={{ fontSize: 20 }} />}
            title="Edit ticket"
            subtitle={
              <Stack
                direction="row"
                spacing={0.75}
                sx={{ alignItems: "center", flexWrap: "wrap", gap: 0.75 }}
              >
                <Typography variant="caption" color="text.secondary" title={ticket.id}>
                  Ticket {formatTicketReference(ticket.id)}
                </Typography>
                <Typography variant="caption" color="text.secondary" noWrap sx={{ maxWidth: 280 }}>
                  {ticket.title}
                </Typography>
                <TicketStatusChip status={ticket.status} />
                <TicketPriorityChip priority={ticket.priority} />
              </Stack>
            }
          >
            {isTicketTerminal(ticket.status) ? (
              <Alert severity="warning" sx={{ mb: 2 }}>
                This ticket is {formatTicketStatus(ticket.status)} and can no longer be edited.
                Change status from the ticket detail page when the workflow allows it.
              </Alert>
            ) : (
              <TicketForm
                mode="edit"
                embedded
                defaultValues={defaultValues}
                users={assigneeOptions}
                usersLoading={usersLoading}
                usersErrorMessage={usersError?.message}
                submitting={submitting}
                serverError={serverError}
                onSubmit={handleSubmit}
                onCancel={() => navigate(backPath)}
              />
            )}
          </ThemedPageCard>
        ) : null}
      </Stack>
    </Box>
  );
}

export default TicketEditPage;