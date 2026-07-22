import Alert, { type AlertProps } from "@mui/material/Alert";
import AlertTitle from "@mui/material/AlertTitle";
import type { SxProps, Theme } from "@mui/material/styles";

type FeedbackAlertProps = {
  severity: AlertProps["severity"];
  message: string;
  title?: string;
  onClose?: () => void;
  sx?: SxProps<Theme>;
};

/**
 * Dismissible inline feedback with live-region semantics for screen readers.
 */
export function FeedbackAlert({
  severity,
  message,
  title,
  onClose,
  sx,
}: FeedbackAlertProps) {
  return (
    <Alert
      severity={severity}
      onClose={onClose}
      role="status"
      aria-live="polite"
      sx={sx}
    >
      {title ? <AlertTitle>{title}</AlertTitle> : null}
      {message}
    </Alert>
  );
}
