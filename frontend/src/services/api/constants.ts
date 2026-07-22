/**
 * API path segments (relative to `appEnv.apiBaseUrl`).
 * Service modules will compose full URLs from these constants.
 */
export const apiPaths = {
  v1: "/api/v1",
  tickets: "/api/v1/tickets",
  users: "/api/v1/users",
} as const;
