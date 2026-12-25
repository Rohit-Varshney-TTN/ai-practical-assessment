import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios";

import { notifySessionExpired } from "@/services/auth/authEvents";
import { refreshAccessToken } from "@/services/auth/tokenRefresh";
import { getAccessToken } from "@/services/auth/tokenStorage";
import { apiPaths } from "@/services/api/constants";
import { appEnv } from "@/utils/env";
import { parseApiError } from "@/utils/apiError";
import { attachCsrfToken, clearCsrfToken } from "@/utils/csrf";

type RetryableRequestConfig = InternalAxiosRequestConfig & {
  _csrfRetry?: boolean;
  _authRetry?: boolean;
  _skipAuthRefresh?: boolean;
};

function isAuthEndpoint(url?: string): boolean {
  if (!url) {
    return false;
  }

  return (
    url.includes(apiPaths.auth.login) ||
    url.includes(apiPaths.auth.refresh) ||
    url.includes(apiPaths.auth.logout)
  );
}

function attachAccessToken(config: InternalAxiosRequestConfig): InternalAxiosRequestConfig {
  const accessToken = getAccessToken();
  if (accessToken) {
    config.headers.set("Authorization", `Bearer ${accessToken}`);
  }
  return config;
}

/**
 * Shared Axios instance for API calls.
 *
 * Attaches JWT access tokens on every request and transparently refreshes
 * expired access tokens before retrying failed requests.
 */
export const httpClient = axios.create({
  baseURL: appEnv.apiBaseUrl,
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
  timeout: appEnv.apiTimeoutMs,
  withCredentials: true,
  // Django/DRF read repeated keys (`status=a&status=b`), not `status[]=a`.
  paramsSerializer: { indexes: null },
});

httpClient.interceptors.request.use(async (config) => {
  const requestConfig = attachAccessToken(config);
  return attachCsrfToken(requestConfig);
});

httpClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as RetryableRequestConfig | undefined;
    const apiError = parseApiError(error);

    if (
      apiError.status === 403 &&
      apiError.code === "PERMISSION_DENIED" &&
      originalRequest &&
      !originalRequest._csrfRetry
    ) {
      clearCsrfToken();
      originalRequest._csrfRetry = true;
      await attachCsrfToken(originalRequest);
      return httpClient.request(originalRequest);
    }

    if (
      apiError.status === 401 &&
      (apiError.code === "AUTHENTICATION_REQUIRED" ||
        apiError.code === "AUTHENTICATION_FAILED") &&
      originalRequest &&
      !originalRequest._authRetry &&
      !originalRequest._skipAuthRefresh &&
      !isAuthEndpoint(originalRequest.url)
    ) {
      originalRequest._authRetry = true;

      try {
        await refreshAccessToken();
        attachAccessToken(originalRequest);
        return httpClient.request(originalRequest);
      } catch {
        notifySessionExpired();
      }
    }

    throw apiError;
  },
);
