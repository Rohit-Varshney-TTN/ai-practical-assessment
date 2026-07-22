import axios from "axios";

import { getApiBaseUrl } from "@/utils/env";

/**
 * Shared Axios instance for API calls.
 * Interceptors and endpoint modules are added when backend APIs are integrated.
 */
export const httpClient = axios.create({
  baseURL: getApiBaseUrl(),
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
  timeout: 30_000,
});
