import Alert from "@mui/material/Alert";
import AlertTitle from "@mui/material/AlertTitle";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";

import { ApiError } from "@/utils/apiError";

type TicketListErrorStateProps = {
  error: ApiError;
  onRetry: () => void;
};

export function TicketListErrorState({ error, onRetry }: TicketListErrorStateProps) {
  const title =
    error.status === 401
      ? "Authentication required"
      : "Unable to load tickets";

  const message =
    error.status === 401
      ? "Sign in to view the ticket list. Authentication will be wired in a later milestone."
      : error.message;

  return (
    <Alert
      severity="error"
      action={
        <Button color="inherit" size="small" onClick={onRetry}>
          Retry
        </Button>
      }
    >
      <AlertTitle>{title}</AlertTitle>
      <Stack spacing={0.5}>
        <span>{message}</span>
        {error.code ? (
          <span style={{ fontSize: "0.85rem", opacity: 0.85 }}>Code: {error.code}</span>
        ) : null}
      </Stack>
    </Alert>
  );
}
