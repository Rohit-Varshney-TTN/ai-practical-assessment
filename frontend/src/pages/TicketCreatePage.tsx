import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { BackButton } from "@/components/common/BackButton";
import { PageHeader } from "@/components/common/PageHeader";
import { PageStack } from "@/components/common/PageStack";
import { TicketForm } from "@/components/tickets/TicketForm";
import { TicketFormSkeleton } from "@/components/tickets/TicketFormSkeleton";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { useUsers } from "@/hooks/useUsers";
import { paths } from "@/routes/paths";
import { createTicket } from "@/services/tickets";
import type { PageLocationState } from "@/types/ui";
import type { TicketFormValues } from "@/types/ticketForm";
import { toCreateTicketPayload } from "@/types/ticketForm";
import { toApiError } from "@/utils/apiError";

export function TicketCreatePage() {
  useDocumentTitle("Create ticket");
  const navigate = useNavigate();
  const { data: users, loading: usersLoading, error: usersError } = useUsers();
  const [submitting, setSubmitting] = useState(false);
  const [serverError, setServerError] = useState<ReturnType<typeof toApiError> | null>(null);

  const handleSubmit = async (values: TicketFormValues) => {
    setSubmitting(true);
    setServerError(null);

    try {
      const ticket = await createTicket(toCreateTicketPayload(values));
      const state: PageLocationState = {
        pageNotice: {
          severity: "success",
          message: "Ticket created successfully.",
        },
      };
      navigate(paths.ticketDetail(ticket.id), { state });
    } catch (error) {
      setServerError(toApiError(error, "Unable to create ticket."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PageStack>
      <BackButton to={paths.tickets} label="Back to tickets" />

      <PageHeader title="Create ticket" subtitle="Submit a new support request." />

      {usersLoading && users.length === 0 ? (
        <TicketFormSkeleton />
      ) : (
        <TicketForm
          mode="create"
          users={users}
          usersLoading={usersLoading}
          usersErrorMessage={usersError?.message}
          submitting={submitting}
          serverError={serverError}
          onSubmit={handleSubmit}
          onCancel={() => navigate(paths.tickets)}
        />
      )}
    </PageStack>
  );
}

export default TicketCreatePage;
