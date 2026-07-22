import ArrowBackOutlinedIcon from "@mui/icons-material/ArrowBackOutlined";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import { useState } from "react";
import { Link as RouterLink, useNavigate } from "react-router-dom";

import { PageHeader } from "@/components/common/PageHeader";
import { TicketForm } from "@/components/tickets/TicketForm";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { useUsers } from "@/hooks/useUsers";
import { paths } from "@/routes/paths";
import { createTicket } from "@/services/tickets";
import type { TicketFormValues } from "@/types/ticketForm";
import { toCreateTicketPayload } from "@/types/ticketForm";
import { ApiError } from "@/utils/apiError";

export function TicketCreatePage() {
  useDocumentTitle("Create ticket");
  const navigate = useNavigate();
  const { data: users, loading: usersLoading, error: usersError } = useUsers();
  const [submitting, setSubmitting] = useState(false);
  const [serverError, setServerError] = useState<ApiError | null>(null);

  const handleSubmit = async (values: TicketFormValues) => {
    setSubmitting(true);
    setServerError(null);

    try {
      const ticket = await createTicket(toCreateTicketPayload(values));
      navigate(paths.ticketDetail(ticket.id));
    } catch (error) {
      setServerError(
        error instanceof ApiError
          ? error
          : new ApiError("Unable to create ticket.", {
              code: "UNKNOWN_ERROR",
              status: 0,
            }),
      );
    } finally {
      setSubmitting(false);
    }
  };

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

      <PageHeader
        title="Create ticket"
        subtitle="Submit a new support request."
      />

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
    </Stack>
  );
}

export default TicketCreatePage;
