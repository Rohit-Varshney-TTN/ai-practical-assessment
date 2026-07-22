/**
 * Typed access to Vite environment variables.
 * API wiring is added in a later milestone.
 */
export function getApiBaseUrl(): string {
  return import.meta.env.VITE_API_URL ?? "";
}

export function isDevelopment(): boolean {
  return import.meta.env.DEV;
}
