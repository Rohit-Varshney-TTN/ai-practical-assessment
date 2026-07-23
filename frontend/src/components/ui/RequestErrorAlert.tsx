import Alert from "@mui/material/Alert";
import AlertTitle from "@mui/material/AlertTitle";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";

import { ApiError } from "@/utils/apiError";

type RequestErrorAlertProps = {
  error: ApiError;
  onRetry: () => void;
  title?: string;
  message?: string;
};

export function RequestErrorAlert({
  error,
  onRetry,
  title,
  message,
}: RequestErrorAlertProps) {
  const resolvedTitle =
    title ??
    (error.status === 401
      ? "Authentication required"
      : error.status === 404
        ? "Not found"
        : "Something went wrong");

  const resolvedMessage =
    message ??
    (error.status === 401
      ? "Your session has expired or you are not signed in. Please sign in again."
      : error.message);

  return (
    <Alert
      severity="error"
      role="alert"
      action={
        <Button color="inherit" size="small" onClick={onRetry}>
          Retry
        </Button>
      }
    >
      <AlertTitle>{resolvedTitle}</AlertTitle>
      <Stack spacing={0.5}>
        <span>{resolvedMessage}</span>
        {error.code ? (
          <span style={{ fontSize: "0.85rem", opacity: 0.85 }}>Code: {error.code}</span>
        ) : null}
      </Stack>
    </Alert>
  );
}
