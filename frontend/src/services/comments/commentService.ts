import type { PaginatedResponse } from "@/types/api";
import type { Comment } from "@/types/comment";
import { apiPaths } from "@/services/api/constants";
import { httpClient } from "@/services/httpClient";

export type CommentListParams = {
  page?: number;
  pageSize?: number;
};

function ticketCommentsPath(ticketId: string): string {
  return `${apiPaths.tickets}/${ticketId}/comments/`;
}

export async function fetchComments(
  ticketId: string,
  params: CommentListParams = {},
): Promise<PaginatedResponse<Comment>> {
  const { page = 1, pageSize = 100 } = params;

  const response = await httpClient.get<PaginatedResponse<Comment>>(
    ticketCommentsPath(ticketId),
    {
      params: {
        page,
        page_size: pageSize,
      },
    },
  );

  return response.data;
}

export type CreateCommentPayload = {
  message: string;
};

export async function createComment(
  ticketId: string,
  payload: CreateCommentPayload,
): Promise<Comment> {
  const response = await httpClient.post<Comment>(ticketCommentsPath(ticketId), payload);
  return response.data;
}
