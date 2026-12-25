import { useCallback, useEffect, useState } from "react";

import { fetchTickets } from "@/services/tickets";
import type { PaginatedResponse } from "@/types/api";
import type { Ticket, TicketListParams } from "@/types/ticket";
import { ApiError } from "@/utils/apiError";

type UseTicketsState = {
  data: PaginatedResponse<Ticket> | null;
  loading: boolean;
  error: ApiError | null;
};

const initialState: UseTicketsState = {
  data: null,
  loading: true,
  error: null,
};

export function useTickets(params: TicketListParams) {
  const [state, setState] = useState<UseTicketsState>(initialState);
  const {
    page = 1,
    pageSize = 25,
    ordering = "-created_at",
    title,
    description,
    scope,
    status,
    priority,
    assignedUser,
  } = params;

  const load = useCallback(async () => {
    setState((current) => ({ ...current, loading: true, error: null }));

    try {
      const data = await fetchTickets({
        page,
        pageSize,
        ordering,
        title,
        description,
        scope,
        status,
        priority,
        assignedUser,
      });
      setState({ data, loading: false, error: null });
    } catch (error) {
      setState({
        data: null,
        loading: false,
        error: error instanceof ApiError ? error : new ApiError("Request failed.", {
          code: "UNKNOWN_ERROR",
          status: 0,
        }),
      });
    }
  }, [
    assignedUser,
    description,
    ordering,
    page,
    pageSize,
    priority,
    scope,
    status,
    title,
  ]);

  useEffect(() => {
    void load();
  }, [load]);

  return {
    ...state,
    reload: load,
  };
}
