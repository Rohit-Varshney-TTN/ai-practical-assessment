import AddOutlinedIcon from "@mui/icons-material/AddOutlined";
import Box from "@mui/material/Box";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { BackButton } from "@/components/common/BackButton";
import { ThemedPageCard } from "@/components/common/ThemedPageCard";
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
    <Box sx={{ width: "100%" }}>
      <Stack spacing={2}>
        <BackButton to={paths.tickets} label="Back to tickets" />

        {usersLoading && users.length === 0 ? (
          <TicketFormSkeleton />
        ) : (
          <ThemedPageCard
            icon={<AddOutlinedIcon sx={{ fontSize: 20 }} />}
            title="Create ticket"
            subtitle={
              <Typography variant="caption" color="text.secondary">
                Submit a new support request — required fields are marked with *
              </Typography>
            }
          >
            <TicketForm
              mode="create"
              embedded
              users={users}
              usersLoading={usersLoading}
              usersErrorMessage={usersError?.message}
              submitting={submitting}
              serverError={serverError}
              onSubmit={handleSubmit}
              onCancel={() => navigate(paths.tickets)}
            />
          </ThemedPageCard>
        )}
      </Stack>
    </Box>
  );
}

export default TicketCreatePage;