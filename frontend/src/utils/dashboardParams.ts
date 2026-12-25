import type { AnalyticsGranularity, DateRangePreset, TicketAnalyticsParams } from "@/types/analytics";
import type { TicketPriority, TicketStatus } from "@/types/ticket";
import { DATE_RANGE_PRESETS } from "@/constants/dashboard";

function toIsoDate(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export function presetToRange(preset: DateRangePreset): { startDate: string; endDate: string } {
  const end = new Date();
  end.setHours(0, 0, 0, 0);

  if (preset === "custom") {
    const start = new Date(end);
    start.setDate(start.getDate() - 6);
    return { startDate: toIsoDate(start), endDate: toIsoDate(end) };
  }

  const config = DATE_RANGE_PRESETS.find((item) => item.value === preset);
  const daysBack = config?.days ?? 6;
  const start = new Date(end);
  start.setDate(start.getDate() - daysBack);
  return { startDate: toIsoDate(start), endDate: toIsoDate(end) };
}

export function inferGranularity(startDate: string, endDate: string): AnalyticsGranularity {
  const start = new Date(`${startDate}T00:00:00`);
  const end = new Date(`${endDate}T00:00:00`);
  const diffDays = Math.round((end.getTime() - start.getTime()) / (24 * 60 * 60 * 1000)) + 1;
  if (diffDays <= 14) {
    return "day";
  }
  if (diffDays <= 90) {
    return "week";
  }
  return "month";
}

export function parseDashboardParams(searchParams: URLSearchParams): {
  preset: DateRangePreset;
  startDate: string;
  endDate: string;
  statuses: TicketStatus[];
  priorities: TicketPriority[];
} {
  const preset = (searchParams.get("range") as DateRangePreset | null) ?? "7d";
  const defaultRange = presetToRange(preset === "custom" ? "7d" : preset);

  const startDate = searchParams.get("start") ?? defaultRange.startDate;
  const endDate = searchParams.get("end") ?? defaultRange.endDate;
  const statuses = searchParams.getAll("status") as TicketStatus[];
  const priorities = searchParams.getAll("priority") as TicketPriority[];

  return {
    preset: searchParams.get("range") ? preset : "7d",
    startDate,
    endDate,
    statuses,
    priorities,
  };
}

export function toAnalyticsParams(parsed: ReturnType<typeof parseDashboardParams>): TicketAnalyticsParams {
  return {
    startDate: parsed.startDate,
    endDate: parsed.endDate,
    granularity: inferGranularity(parsed.startDate, parsed.endDate),
    statuses: parsed.statuses.length > 0 ? parsed.statuses : undefined,
    priorities: parsed.priorities.length > 0 ? parsed.priorities : undefined,
  };
}

export function formatDurationSeconds(seconds: number | null): string {
  if (seconds === null || Number.isNaN(seconds)) {
    return "—";
  }
  const hours = seconds / 3600;
  if (hours < 48) {
    return `${hours.toFixed(1)} hrs`;
  }
  const days = hours / 24;
  return `${days.toFixed(1)} days`;
}