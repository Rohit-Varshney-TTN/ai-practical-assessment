import { useCallback, useEffect, useState } from "react";

import { fetchTicketAnalytics } from "@/services/tickets/analyticsService";
import type { TicketAnalyticsParams, TicketAnalyticsResponse } from "@/types/analytics";
import { ApiError } from "@/utils/apiError";

type UseTicketAnalyticsState = {
  data: TicketAnalyticsResponse | null;
  loading: boolean;
  error: ApiError | null;
};

const initialState: UseTicketAnalyticsState = {
  data: null,
  loading: true,
  error: null,
};

export function useTicketAnalytics(params: TicketAnalyticsParams) {
  const [state, setState] = useState<UseTicketAnalyticsState>(initialState);
  const { startDate, endDate, granularity, statuses, priorities } = params;

  const statusKey = statuses?.join(",") ?? "";
  const priorityKey = priorities?.join(",") ?? "";

  const load = useCallback(async () => {
    setState((current) => ({ ...current, loading: true, error: null }));
    try {
      const data = await fetchTicketAnalytics({
        startDate,
        endDate,
        granularity,
        statuses,
        priorities,
      });
      setState({ data, loading: false, error: null });
    } catch (error) {
      setState({
        data: null,
        loading: false,
        error:
          error instanceof ApiError
            ? error
            : new ApiError("Unable to load dashboard.", {
                code: "UNKNOWN_ERROR",
                status: 0,
              }),
      });
    }
  }, [endDate, granularity, priorityKey, priorities, startDate, statusKey, statuses]);

  useEffect(() => {
    void load();
  }, [load]);

  return {
    ...state,
    reload: load,
  };
}