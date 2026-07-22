import type { PaginatedResponse } from "@/types/api";
import type { Ticket, TicketDetail, TicketListParams } from "@/types/ticket";
import { apiPaths } from "@/services/api/constants";
import { httpClient } from "@/services/httpClient";

export async function fetchTickets(
  params: TicketListParams = {},
): Promise<PaginatedResponse<Ticket>> {
  const { page = 1, pageSize = 25, ordering = "-created_at" } = params;

  const response = await httpClient.get<PaginatedResponse<Ticket>>(apiPaths.tickets, {
    params: {
      page,
      page_size: pageSize,
      ordering,
    },
  });

  return response.data;
}

export async function fetchTicketById(ticketId: string): Promise<TicketDetail> {
  const response = await httpClient.get<TicketDetail>(
    `${apiPaths.tickets}/${ticketId}/`,
  );

  return response.data;
}
