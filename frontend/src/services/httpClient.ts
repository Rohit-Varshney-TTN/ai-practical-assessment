import axios from "axios";

import { appEnv } from "@/utils/env";

/**
 * Shared Axios instance for API calls.
 * Interceptors and endpoint modules are added when backend APIs are integrated.
 */
export const httpClient = axios.create({
  baseURL: appEnv.apiBaseUrl,
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
  timeout: appEnv.apiTimeoutMs,
});
