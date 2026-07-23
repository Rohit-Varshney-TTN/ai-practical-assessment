import axios from "axios";

import { apiPaths } from "@/services/api/constants";
import type { LoginCredentials, LoginResponse, RefreshResponse } from "@/types/auth";
import type { UserSummary } from "@/types/user";
import { appEnv } from "@/utils/env";

/**
 * Bare Axios client for authentication endpoints.
 *
 * Intentionally separate from `httpClient` so login/refresh requests are not
 * intercepted by the JWT refresh logic.
 */
const authHttp = axios.create({
  baseURL: appEnv.apiBaseUrl,
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
  timeout: appEnv.apiTimeoutMs,
});

export async function postLogin(credentials: LoginCredentials): Promise<LoginResponse> {
  const response = await authHttp.post<LoginResponse>(apiPaths.auth.login, credentials);
  return response.data;
}

export async function postRefresh(refresh: string): Promise<RefreshResponse> {
  const response = await authHttp.post<RefreshResponse>(apiPaths.auth.refresh, { refresh });
  return response.data;
}

export async function postLogout(refresh: string): Promise<void> {
  await authHttp.post(apiPaths.auth.logout, { refresh });
}

export async function fetchProfile(accessToken: string): Promise<UserSummary> {
  const response = await authHttp.get<UserSummary>(apiPaths.auth.me, {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  });
  return response.data;
}
