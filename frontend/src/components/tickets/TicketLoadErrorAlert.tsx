import { RequestErrorAlert } from "@/components/ui/RequestErrorAlert";
import type { ApiError } from "@/utils/apiError";

type TicketLoadErrorAlertProps = {
  error: ApiError;
  onRetry: () => void;
};

export function TicketLoadErrorAlert({ error, onRetry }: TicketLoadErrorAlertProps) {
  const isNotFound = error.status === 404;

  return (
    <RequestErrorAlert
      error={error}
      onRetry={onRetry}
      title={isNotFound ? "Ticket not found" : "Unable to load ticket"}
      message={
        isNotFound
          ? "The ticket you requested does not exist or may have been removed."
          : undefined
      }
    />
  );
}
