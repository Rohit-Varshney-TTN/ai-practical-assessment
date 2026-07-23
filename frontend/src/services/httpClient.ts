import axios from "axios";

import { appEnv } from "@/utils/env";
import { parseApiError } from "@/utils/apiError";
import { attachCsrfToken, clearCsrfToken } from "@/utils/csrf";

/**
 * Shared Axios instance for API calls.
 *
 * Configured from `appEnv` (see `utils/env.ts` and root `.env`).
 * Sends cookies for session-based auth when the API is on a credentialed origin.
 * Unsafe requests include the Django CSRF token via `X-CSRFToken`.
 */
export const httpClient = axios.create({
  baseURL: appEnv.apiBaseUrl,
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
  timeout: appEnv.apiTimeoutMs,
  withCredentials: true,
});

httpClient.interceptors.request.use(attachCsrfToken);

httpClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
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

    throw apiError;
  },
);