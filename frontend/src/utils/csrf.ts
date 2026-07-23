import axios, { type InternalAxiosRequestConfig } from "axios";

import { appEnv } from "@/utils/env";

const CSRF_HEADER = "X-CSRFToken";
const MUTATING_METHODS = new Set(["POST", "PUT", "PATCH", "DELETE"]);

let csrfTokenPromise: Promise<string> | null = null;

function isMutatingRequest(method?: string): boolean {
  return MUTATING_METHODS.has((method ?? "GET").toUpperCase());
}

/**
 * Fetch a CSRF token from the API for session-authenticated unsafe requests.
 *
 * Uses a standalone axios call (not `httpClient`) to avoid interceptor recursion.
 */
export function fetchCsrfToken(): Promise<string> {
  if (!csrfTokenPromise) {
    csrfTokenPromise = axios
      .get<{ csrfToken: string }>(`${appEnv.apiBaseUrl}/api/v1/auth/csrf/`, {
        withCredentials: true,
        headers: { Accept: "application/json" },
      })
      .then((response) => response.data.csrfToken)
      .catch((error) => {
        csrfTokenPromise = null;
        throw error;
      });
  }

  return csrfTokenPromise;
}

/** Clear the cached CSRF token (e.g. after a 403 retry). */
export function clearCsrfToken(): void {
  csrfTokenPromise = null;
}

export async function attachCsrfToken(
  config: InternalAxiosRequestConfig,
): Promise<InternalAxiosRequestConfig> {
  if (!isMutatingRequest(config.method)) {
    return config;
  }

  const token = await fetchCsrfToken();
  config.headers.set(CSRF_HEADER, token);
  return config;
}
