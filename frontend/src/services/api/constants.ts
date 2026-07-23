/**
 * API path segments (relative to `appEnv.apiBaseUrl`).
 * Service modules will compose full URLs from these constants.
 */
export const apiPaths = {
  v1: "/api/v1",
  auth: {
    login: "/api/v1/auth/login/",
    refresh: "/api/v1/auth/token/refresh/",
    logout: "/api/v1/auth/logout/",
    me: "/api/v1/auth/me/",
    csrf: "/api/v1/auth/csrf/",
  },
  tickets: "/api/v1/tickets",
  users: "/api/v1/users",
} as const;
