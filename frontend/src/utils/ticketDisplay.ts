/** Compact ticket reference for headers (full id remains in tooltip / copy). */
export function formatTicketReference(ticketId: string): string {
  if (ticketId.length <= 14) {
    return `#${ticketId}`;
  }
  return `#${ticketId.slice(0, 8)}…`;
}