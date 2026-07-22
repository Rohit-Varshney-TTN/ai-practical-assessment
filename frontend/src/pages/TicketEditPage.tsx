import Alert from "@mui/material/Alert";
import { useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { BackButton } from "@/components/common/BackButton";
import { PageHeader } from "@/components/common/PageHeader";
import { PageStack } from "@/components/common/PageStack";
import { TicketForm } from "@/components/tickets/TicketForm";
import { TicketFormSkeleton } from "@/components/tickets/TicketFormSkeleton";
import { TicketLoadErrorAlert } from "@/components/tickets/TicketLoadErrorAlert";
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
    <PageStack>
      <BackButton to={backPath} label="Back to ticket" />

      {loading ? <TicketFormSkeleton /> : null}

      {error ? <TicketLoadErrorAlert error={error} onRetry={reload} /> : null}

      {!loading && !error && ticket ? (
        <>
          <PageHeader title="Edit ticket" subtitle={`Ticket #${ticket.id}`} />

          {isTicketTerminal(ticket.status) ? (
            <Alert severity="warning">
              This ticket is {formatTicketStatus(ticket.status)} and can no longer be edited.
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
    </PageStack>
  );
}

export default TicketEditPage;
