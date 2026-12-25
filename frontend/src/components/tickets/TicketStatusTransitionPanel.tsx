import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { useState } from "react";

import { ContentCard } from "@/components/common/ContentCard";
import { TicketStatusChip } from "@/components/tickets/TicketStatusChip";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import {
  getAllowedTicketTransitions,
  getTicketTransitionAction,
} from "@/constants/ticketWorkflow";
import { transitionTicket } from "@/services/tickets";
import type { TicketStatus } from "@/types/ticket";
import { ApiError, toApiError } from "@/utils/apiError";
import { formatTicketStatus } from "@/utils/format";

type TicketStatusTransitionPanelProps = {
  ticketId: string;
  status: TicketStatus;
  onTransitioned: (nextStatus: TicketStatus) => void;
  /** Render inside a themed page card body (no extra outer card). */
  embedded?: boolean;
};

function transitionErrorMessage(error: ApiError): string {
  const statusDetail = error.details.find((item) => item.field === "status");
  return statusDetail?.message ?? error.message;
}

export function TicketStatusTransitionPanel({
  ticketId,
  status,
  onTransitioned,
  embedded = false,
}: TicketStatusTransitionPanelProps) {
  const allowedTargets = getAllowedTicketTransitions(status);
  const [pendingTarget, setPendingTarget] = useState<TicketStatus | null>(null);
  const [confirmTarget, setConfirmTarget] = useState<TicketStatus | null>(null);
  const [activeTarget, setActiveTarget] = useState<TicketStatus | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const busy = activeTarget !== null;

  const runTransition = async (targetStatus: TicketStatus) => {
    setConfirmTarget(null);
    setPendingTarget(null);
    setActiveTarget(targetStatus);
    setError(null);

    try {
      const updated = await transitionTicket(ticketId, targetStatus);
      onTransitioned(updated.status);
    } catch (caught) {
      setError(toApiError(caught, "Unable to update ticket status."));
    } finally {
      setActiveTarget(null);
    }
  };

  const handleActionClick = (targetStatus: TicketStatus) => {
    const action = getTicketTransitionAction(status, targetStatus);
    if (action.confirm) {
      setConfirmTarget(targetStatus);
      setPendingTarget(targetStatus);
      return;
    }
    void runTransition(targetStatus);
  };

  const confirmAction =
    confirmTarget !== null ? getTicketTransitionAction(status, confirmTarget) : null;

  const body = (
    <Stack spacing={1.25}>
      <Box
        sx={{
          display: "flex",
          flexDirection: { xs: "column", md: "row" },
          alignItems: { xs: "flex-start", md: "center" },
          justifyContent: "space-between",
          gap: 1.25,
        }}
      >
        <Stack direction="row" spacing={1} sx={{ alignItems: "center", flexShrink: 0 }}>
          {!embedded ? (
            <Typography variant="overline" color="text.secondary" sx={{ fontWeight: 700 }}>
              Workflow
            </Typography>
          ) : null}
          <Typography variant="body2" color="text.secondary">
            {embedded ? "Update status" : "Current status"}
          </Typography>
          <TicketStatusChip status={status} />
        </Stack>

        {allowedTargets.length > 0 ? (
          <Stack
            direction="row"
            spacing={1}
            sx={{ flexWrap: "wrap", gap: 1, width: { xs: "100%", md: "auto" } }}
          >
            {allowedTargets.map((targetStatus) => {
              const action = getTicketTransitionAction(status, targetStatus);
              const isLoading = activeTarget === targetStatus;
              return (
                <Button
                  key={targetStatus}
                  size="small"
                  variant={action.buttonVariant}
                  color={action.buttonColor === "inherit" ? undefined : action.buttonColor}
                  disabled={busy}
                  onClick={() => handleActionClick(targetStatus)}
                  startIcon={
                    isLoading ? <CircularProgress size={14} color="inherit" /> : undefined
                  }
                >
                  {isLoading ? "Updating…" : action.label}
                </Button>
              );
            })}
          </Stack>
        ) : (
          <Typography variant="body2" color="text.secondary" sx={{ maxWidth: 420 }}>
            {formatTicketStatus(status)} tickets are read-only — no further workflow steps.
          </Typography>
        )}
      </Box>

      {error ? (
        <Alert severity="error" onClose={() => setError(null)}>
          {transitionErrorMessage(error)}
        </Alert>
      ) : null}
    </Stack>
  );

  return (
    <>
      {embedded ? body : <ContentCard>{body}</ContentCard>}

      {confirmAction?.confirm && pendingTarget ? (
        <ConfirmDialog
          open={confirmTarget !== null}
          title={confirmAction.confirm.title}
          description={confirmAction.confirm.description}
          confirmLabel={confirmAction.confirm.confirmLabel}
          confirmColor={confirmAction.confirm.confirmColor}
          cancelLabel="Go back"
          onCancel={() => {
            setConfirmTarget(null);
            setPendingTarget(null);
          }}
          onConfirm={() => {
            void runTransition(pendingTarget);
          }}
        />
      ) : null}
    </>
  );
}