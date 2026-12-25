import { httpClient } from "@/services/httpClient";
import { apiPaths } from "@/services/api/constants";
import type { TicketAnalyticsParams, TicketAnalyticsResponse } from "@/types/analytics";

export async function fetchTicketAnalytics(
  params: TicketAnalyticsParams,
): Promise<TicketAnalyticsResponse> {
  const query: Record<string, string | string[]> = {
    start_date: params.startDate,
    end_date: params.endDate,
  };

  if (params.granularity) {
    query.granularity = params.granularity;
  }
  if (params.statuses?.length) {
    query.status = params.statuses;
  }
  if (params.priorities?.length) {
    query.priority = params.priorities;
  }

  const response = await httpClient.get<TicketAnalyticsResponse>(
    `${apiPaths.tickets}/analytics/`,
    { params: query },
  );
  return response.data;
}