import type { Ticket, TicketPriority, TicketStatus } from "@/types/ticket";

export type AnalyticsGranularity = "day" | "week" | "month";

export type DateRangePreset = "today" | "7d" | "30d" | "90d" | "custom";

export interface TicketAnalyticsParams {
  startDate: string;
  endDate: string;
  granularity?: AnalyticsGranularity;
  statuses?: TicketStatus[];
  priorities?: TicketPriority[];
}

export interface TicketAnalyticsKpis {
  total_tickets: number;
  open_in_progress: number;
  resolved_closed: number;
  high_critical: number;
  avg_resolution_seconds: number | null;
}

export interface TicketTimeSeriesPoint {
  period_start: string;
  created: number;
  resolved: number;
}

export interface StatusBucket {
  status: TicketStatus;
  count: number;
  percentage: number;
}

export interface PriorityBucket {
  priority: TicketPriority;
  count: number;
  percentage: number;
}

export interface PriorityStatusMatrixCell {
  priority: TicketPriority;
  status: TicketStatus;
  count: number;
}

export interface TicketAnalyticsMeta {
  start_date: string;
  end_date: string;
  granularity: AnalyticsGranularity;
}

export interface TicketAnalyticsResponse {
  kpis: TicketAnalyticsKpis;
  tickets_over_time: TicketTimeSeriesPoint[];
  by_status: StatusBucket[];
  by_priority: PriorityBucket[];
  priority_status_matrix: PriorityStatusMatrixCell[];
  urgent_tickets: Ticket[];
  meta: TicketAnalyticsMeta;
}