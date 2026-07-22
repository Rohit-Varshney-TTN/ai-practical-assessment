import type { PaginatedResponse } from "@/types/api";
import type { Ticket, TicketDetail, TicketListParams } from "@/types/ticket";
import type { CreateTicketPayload, UpdateTicketPayload } from "@/types/ticketForm";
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

export async function createTicket(payload: CreateTicketPayload): Promise<Ticket> {
  const response = await httpClient.post<Ticket>(`${apiPaths.tickets}/`, payload);
  return response.data;
}

export async function updateTicket(
  ticketId: string,
  payload: UpdateTicketPayload,
): Promise<Ticket> {
  const response = await httpClient.patch<Ticket>(
    `${apiPaths.tickets}/${ticketId}/`,
    payload,
  );

  return response.data;
}
