import type { PaginatedResponse } from "@/types/api";
import type { UserSummary } from "@/types/user";
import { apiPaths } from "@/services/api/constants";
import { httpClient } from "@/services/httpClient";

export type UserListParams = {
  page?: number;
  pageSize?: number;
  search?: string;
};

export async function fetchUsers(
  params: UserListParams = {},
): Promise<PaginatedResponse<UserSummary>> {
  const { page = 1, pageSize = 100, search } = params;

  const response = await httpClient.get<PaginatedResponse<UserSummary>>(apiPaths.users, {
    params: {
      page,
      page_size: pageSize,
      ...(search ? { search } : {}),
    },
  });

  return response.data;
}
