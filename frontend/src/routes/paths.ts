/**
 * Central route path constants.
 */
export const paths = {
  home: "/",
  tickets: "/tickets",
  ticketDetail: (ticketId: string) => `/tickets/${ticketId}`,
} as const;
