import axios from "axios";

import { appEnv } from "@/utils/env";
import { parseApiError } from "@/utils/apiError";

/**
 * Shared Axios instance for API calls.
 *
 * Configured from `appEnv` (see `utils/env.ts` and root `.env`).
 * Sends cookies for session-based auth when the API is on a credentialed origin.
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

httpClient.interceptors.response.use(
  (response) => response,
  (error) => Promise.reject(parseApiError(error)),
);
