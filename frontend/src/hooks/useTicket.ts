import { useCallback, useEffect, useState } from "react";

import { fetchTicketById } from "@/services/tickets";
import type { TicketDetail } from "@/types/ticket";
import { ApiError } from "@/utils/apiError";

type UseTicketState = {
  data: TicketDetail | null;
  loading: boolean;
  error: ApiError | null;
};

const initialState: UseTicketState = {
  data: null,
  loading: true,
  error: null,
};

export function useTicket(ticketId: string | undefined) {
  const [state, setState] = useState<UseTicketState>(initialState);

  const load = useCallback(async () => {
    if (!ticketId) {
      setState({
        data: null,
        loading: false,
        error: new ApiError("Ticket ID is required.", {
          code: "VALIDATION_ERROR",
          status: 400,
        }),
      });
      return;
    }

    setState((current) => ({ ...current, loading: true, error: null }));

    try {
      const data = await fetchTicketById(ticketId);
      setState({ data, loading: false, error: null });
    } catch (error) {
      setState({
        data: null,
        loading: false,
        error:
          error instanceof ApiError
            ? error
            : new ApiError("Request failed.", {
                code: "UNKNOWN_ERROR",
                status: 0,
              }),
      });
    }
  }, [ticketId]);

  useEffect(() => {
    void load();
  }, [load]);

  return {
    ...state,
    reload: load,
  };
}
