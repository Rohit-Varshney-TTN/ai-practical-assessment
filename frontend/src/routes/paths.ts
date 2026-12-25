/**
 * Central route path constants.
 */
export const paths = {
  home: "/",
  dashboard: "/",
  login: "/login",
  tickets: "/tickets",
  ticketCreate: "/tickets/new",
  ticketDetail: (ticketId: string) => `/tickets/${ticketId}`,
  ticketEdit: (ticketId: string) => `/tickets/${ticketId}/edit`,
} as const;
