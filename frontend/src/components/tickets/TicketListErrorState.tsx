import { RequestErrorAlert } from "@/components/ui/RequestErrorAlert";
import { ApiError } from "@/utils/apiError";

type TicketListErrorStateProps = {
  error: ApiError;
  onRetry: () => void;
};

export function TicketListErrorState({ error, onRetry }: TicketListErrorStateProps) {
  return (
    <RequestErrorAlert
      error={error}
      onRetry={onRetry}
      title={
        error.status === 401 ? "Authentication required" : "Unable to load tickets"
      }
      message={
        error.status === 401
          ? "Sign in to view the ticket list. Authentication will be wired in a later milestone."
          : undefined
      }
    />
  );
}
