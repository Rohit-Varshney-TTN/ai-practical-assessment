/**
 * Shared Axios instance for API calls.
 *
 * Configured from `appEnv` (see `utils/env.ts` and root `.env`).
 * Request/response interceptors and endpoint modules are added when
 * backend APIs are integrated — no network calls are made at startup.
 */
import axios from "axios";

import { appEnv } from "@/utils/env";

export const httpClient = axios.create({
  baseURL: appEnv.apiBaseUrl,
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
  timeout: appEnv.apiTimeoutMs,
});
