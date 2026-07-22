import ArrowBackOutlinedIcon from "@mui/icons-material/ArrowBackOutlined";
import Alert from "@mui/material/Alert";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import { useMemo, useState } from "react";
import { Link as RouterLink, useNavigate, useParams } from "react-router-dom";

import { PageHeader } from "@/components/common/PageHeader";
import { RequestErrorAlert } from "@/components/ui/RequestErrorAlert";
import { TicketDetailSkeleton } from "@/components/tickets/TicketDetailSkeleton";
import { TicketForm } from "@/components/tickets/TicketForm";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { useTicket } from "@/hooks/useTicket";
import { useUsers } from "@/hooks/useUsers";
import { paths } from "@/routes/paths";
import { updateTicket } from "@/services/tickets";
import type { TicketFormValues } from "@/types/ticketForm";
import { isTicketTerminal, ticketToFormValues, toUpdateTicketPayload } from "@/types/ticketForm";
import { ApiError } from "@/utils/apiError";

export function TicketEditPage() {
  const { ticketId } = useParams<{ ticketId: string }>();
  const navigate = useNavigate();
  const { data: ticket, loading, error, reload } = useTicket(ticketId);
  const { data: users, loading: usersLoading, error: usersError } = useUsers();
  const [submitting, setSubmitting] = useState(false);
  const [serverError, setServerError] = useState<ApiError | null>(null);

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
      navigate(paths.ticketDetail(ticketId));
    } catch (error) {
      setServerError(
        error instanceof ApiError
          ? error
          : new ApiError("Unable to update ticket.", {
              code: "UNKNOWN_ERROR",
              status: 0,
            }),
      );
    } finally {
      setSubmitting(false);
    }
  };

  const backPath = ticketId ? paths.ticketDetail(ticketId) : paths.tickets;

  return (
    <Stack spacing={3}>
      <Button
        component={RouterLink}
        to={backPath}
        startIcon={<ArrowBackOutlinedIcon />}
        sx={{ alignSelf: "flex-start" }}
      >
        Back to ticket
      </Button>

      {loading ? <TicketDetailSkeleton /> : null}

      {error ? (
        <RequestErrorAlert
          error={error}
          onRetry={reload}
          title={error.status === 404 ? "Ticket not found" : "Unable to load ticket"}
          message={
            error.status === 404
              ? "The ticket you requested does not exist or may have been removed."
              : undefined
          }
        />
      ) : null}

      {!loading && !error && ticket ? (
        <>
          <PageHeader title="Edit ticket" subtitle={`Ticket #${ticket.id}`} />

          {isTicketTerminal(ticket.status) ? (
            <Alert severity="warning">
              This ticket is {ticket.status.replace("_", " ")} and can no longer be edited.
            </Alert>
          ) : (
            <TicketForm
              mode="edit"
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
        </>
      ) : null}
    </Stack>
  );
}

export default TicketEditPage;
