/**
 * Typed access to Vite environment variables.
 *
 * Variables must be prefixed with `VITE_` and defined in the repository-root
 * `.env` file (see `.env.example`). Vite exposes them via `import.meta.env`.
 */

const DEFAULT_API_URL = "http://localhost:8000";
const DEFAULT_APP_NAME = "Support Tickets";
const DEFAULT_API_TIMEOUT_MS = 30_000;

function readApiBaseUrl(): string {
  const value = import.meta.env.VITE_API_URL?.trim();
  if (value) {
    return value.replace(/\/$/, "");
  }

  if (import.meta.env.DEV) {
    console.warn(
      `[env] VITE_API_URL is not set; using default ${DEFAULT_API_URL}`,
    );
  }

  return DEFAULT_API_URL;
}

function readAppName(): string {
  return import.meta.env.VITE_APP_NAME?.trim() || DEFAULT_APP_NAME;
}

function readApiTimeoutMs(): number {
  const raw = import.meta.env.VITE_API_TIMEOUT_MS;
  if (!raw) {
    return DEFAULT_API_TIMEOUT_MS;
  }

  const parsed = Number.parseInt(raw, 10);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : DEFAULT_API_TIMEOUT_MS;
}

export const appEnv = {
  apiBaseUrl: readApiBaseUrl(),
  appName: readAppName(),
  apiTimeoutMs: readApiTimeoutMs(),
  isDevelopment: import.meta.env.DEV,
  isProduction: import.meta.env.PROD,
} as const;

/** @deprecated Use `appEnv.apiBaseUrl` instead. */
export function getApiBaseUrl(): string {
  return appEnv.apiBaseUrl;
}

/** @deprecated Use `appEnv.isDevelopment` instead. */
export function isDevelopment(): boolean {
  return appEnv.isDevelopment;
}
