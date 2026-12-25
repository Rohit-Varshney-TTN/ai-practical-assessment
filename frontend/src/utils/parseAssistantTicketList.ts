export type ParsedAssistantTicket = {
  title: string;
  status: string;
  priority: string;
  assignee?: string;
  ticketId?: string;
};

const ITEM_RE = /^\d+\.\s+\*\*(.+)\*\*\s*$/;
const META_RE = /Status:\s*([^·]+)\s*·\s*Priority:\s*([^·]+)(?:\s*·\s*Assignee:\s*(.+))?$/i;
const ID_RE = /ID:\s*`?([0-9a-f-]{36})`?/i;

export function parseAssistantTicketList(
  content: string,
): { intro: string; tickets: ParsedAssistantTicket[] } | null {
  const lines = content.split("\n");
  const tickets: ParsedAssistantTicket[] = [];
  let introLines: string[] = [];
  let current: Partial<ParsedAssistantTicket> | null = null;
  let sawTicket = false;

  for (const raw of lines) {
    const line = raw.trim();
    if (!line) {
      continue;
    }

    const titleMatch = line.match(ITEM_RE);
    if (titleMatch) {
      sawTicket = true;
      if (current?.title) {
        tickets.push(current as ParsedAssistantTicket);
      }
      current = { title: titleMatch[1]?.trim() ?? "" };
      continue;
    }

    if (!sawTicket) {
      introLines.push(raw);
      continue;
    }

    if (!current) {
      continue;
    }

    const metaMatch = line.match(META_RE);
    if (metaMatch) {
      current.status = metaMatch[1]?.trim() ?? "";
      current.priority = metaMatch[2]?.trim() ?? "";
      current.assignee = metaMatch[3]?.trim();
      continue;
    }

    const idMatch = line.match(ID_RE);
    if (idMatch) {
      current.ticketId = idMatch[1];
    }
  }

  if (current?.title) {
    tickets.push(current as ParsedAssistantTicket);
  }

  if (tickets.length === 0) {
    return null;
  }

  return {
    intro: introLines.join("\n").trim(),
    tickets,
  };
}

export function mapStatusToken(value: string): string {
  return value.toLowerCase().replace(/\s+/g, "_");
}

export function mapPriorityToken(value: string): string {
  return value.toLowerCase().replace(/\s+/g, "_");
}