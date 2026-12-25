import {
  DEFAULT_TICKET_LIST_SCOPE,
  DEFAULT_TICKET_ORDERING,
  DEFAULT_TICKET_PAGE_SIZE,
  TICKET_FILTER_QUERY_KEYS,
} from "@/constants/tickets";
import type { TicketListParams, TicketListScope, TicketPriority, TicketStatus } from "@/types/ticket";

function parsePositiveInt(value: string | null, fallback: number): number {
  const parsed = Number.parseInt(value ?? "", 10);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
}

function parseEnumValue<T extends string>(
  value: string | null,
  allowed: readonly T[],
): T | undefined {
  if (!value || !allowed.includes(value as T)) {
    return undefined;
  }

  return value as T;
}

const TICKET_STATUSES: TicketStatus[] = [
  "open",
  "in_progress",
  "resolved",
  "closed",
  "cancelled",
];

const TICKET_PRIORITIES: TicketPriority[] = ["low", "medium", "high", "critical"];

function parseListScope(value: string | null): TicketListScope {
  return value === "mine" ? "mine" : DEFAULT_TICKET_LIST_SCOPE;
}

export function parseTicketListParams(searchParams: URLSearchParams): TicketListParams {
  const scope = parseListScope(searchParams.get("scope"));

  return {
    page: parsePositiveInt(searchParams.get("page"), 1),
    pageSize: parsePositiveInt(searchParams.get("page_size"), DEFAULT_TICKET_PAGE_SIZE),
    ordering: searchParams.get("ordering") ?? DEFAULT_TICKET_ORDERING,
    scope,
    title: searchParams.get("title")?.trim() || undefined,
    description: searchParams.get("description")?.trim() || undefined,
    status: parseEnumValue(searchParams.get("status"), TICKET_STATUSES),
    priority: parseEnumValue(searchParams.get("priority"), TICKET_PRIORITIES),
    assignedUser: searchParams.get("assigned_user") || undefined,
  };
}

export function buildTicketApiParams(
  params: TicketListParams,
  options: { includePagination?: boolean; includeScope?: boolean } = {},
): Record<string, string | number> {
  const { includePagination = true, includeScope = true } = options;
  const apiParams: Record<string, string | number> = {};

  if (includePagination) {
    apiParams.page = params.page ?? 1;
    apiParams.page_size = params.pageSize ?? DEFAULT_TICKET_PAGE_SIZE;
  }

  if (params.ordering) {
    apiParams.ordering = params.ordering;
  }

  if (includeScope && params.scope === "mine") {
    apiParams.scope = "mine";
  }

  if (params.title) {
    apiParams.title = params.title;
  }

  if (params.description) {
    apiParams.description = params.description;
  }

  if (params.status) {
    apiParams.status = params.status;
  }

  if (params.priority) {
    apiParams.priority = params.priority;
  }

  if (params.assignedUser) {
    apiParams.assigned_user = params.assignedUser;
  }

  return apiParams;
}

export function hasActiveTicketFilters(params: TicketListParams): boolean {
  return TICKET_FILTER_QUERY_KEYS.some((key) => {
    switch (key) {
      case "title":
        return Boolean(params.title);
      case "description":
        return Boolean(params.description);
      case "status":
        return Boolean(params.status);
      case "priority":
        return Boolean(params.priority);
      case "assigned_user":
        return Boolean(params.assignedUser);
      default:
        return false;
    }
  });
}

export function ticketFiltersToQueryUpdates(
  filters: Pick<
    TicketListParams,
    "title" | "description" | "status" | "priority" | "assignedUser"
  >,
): Record<string, string | null> {
  return {
    title: filters.title ?? null,
    description: filters.description ?? null,
    status: filters.status ?? null,
    priority: filters.priority ?? null,
    assigned_user: filters.assignedUser ?? null,
  };
}

export function clearTicketFilterParams(): Record<string, null> {
  return Object.fromEntries(TICKET_FILTER_QUERY_KEYS.map((key) => [key, null]));
}

function parseContentDispositionFilename(header: string | undefined): string | null {
  if (!header) {
    return null;
  }

  const utf8Match = /filename\*=UTF-8''([^;]+)/i.exec(header);
  if (utf8Match?.[1]) {
    return decodeURIComponent(utf8Match[1]);
  }

  const asciiMatch = /filename="([^"]+)"/i.exec(header);
  return asciiMatch?.[1] ?? null;
}

export function extractDownloadFilename(
  contentDisposition: string | undefined,
  fallback: string,
): string {
  return parseContentDispositionFilename(contentDisposition) ?? fallback;
}

export function triggerBrowserDownload(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.rel = "noopener";
  document.body.append(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
