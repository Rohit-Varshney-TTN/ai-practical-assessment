import type { PaginatedResponse } from "@/types/api";
import type { Ticket, TicketDetail, TicketListParams, TicketStatus } from "@/types/ticket";
import type { CreateTicketPayload, UpdateTicketPayload } from "@/types/ticketForm";
import { apiPaths } from "@/services/api/constants";
import { httpClient } from "@/services/httpClient";
import {
  buildTicketApiParams,
  extractDownloadFilename,
} from "@/utils/ticketListParams";

export async function fetchTickets(
  params: TicketListParams = {},
): Promise<PaginatedResponse<Ticket>> {
  const response = await httpClient.get<PaginatedResponse<Ticket>>(`${apiPaths.tickets}/`, {
    params: buildTicketApiParams(params),
  });

  return response.data;
}

export type ExportTicketsResult = {
  blob: Blob;
  filename: string;
};

export async function exportTicketsCsv(
  params: TicketListParams = {},
): Promise<ExportTicketsResult> {
  const response = await httpClient.get<Blob>(`${apiPaths.tickets}/export/`, {
    params: buildTicketApiParams(params, { includePagination: false, includeScope: false }),
    responseType: "blob",
  });

  const filename = extractDownloadFilename(
    response.headers["content-disposition"],
    `my-tickets-${new Date().toISOString().slice(0, 10)}.csv`,
  );

  return {
    blob: response.data,
    filename,
  };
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

export async function transitionTicket(
  ticketId: string,
  status: TicketStatus,
): Promise<Ticket> {
  const response = await httpClient.post<Ticket>(
    `${apiPaths.tickets}/${ticketId}/transition/`,
    { status },
  );

  return response.data;
}
