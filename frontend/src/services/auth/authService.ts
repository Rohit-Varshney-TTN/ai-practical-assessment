import { httpClient } from "@/services/httpClient";
import { apiPaths } from "@/services/api/constants";
import type { LoginCredentials, LoginResponse } from "@/types/auth";
import type { UserSummary } from "@/types/user";

import { postLogin, postLogout } from "@/services/auth/authApi";
import { clearTokens, getRefreshToken, setTokens } from "@/services/auth/tokenStorage";

export async function login(credentials: LoginCredentials): Promise<LoginResponse> {
  const response = await postLogin(credentials);
  setTokens({ access: response.access, refresh: response.refresh });
  return response;
}

export async function fetchCurrentUser(): Promise<UserSummary> {
  const response = await httpClient.get<UserSummary>(apiPaths.auth.me);
  return response.data;
}

export async function logout(): Promise<void> {
  const refresh = getRefreshToken();

  if (refresh) {
    try {
      await postLogout(refresh);
    } catch {
      // Clear local session even when the server rejects the token.
    }
  }

  clearTokens();
}
