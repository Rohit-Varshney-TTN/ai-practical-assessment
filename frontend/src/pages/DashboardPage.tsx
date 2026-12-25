import Box from "@mui/material/Box";
import Grid from "@mui/material/Grid";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { useCallback, useMemo } from "react";
import { useSearchParams } from "react-router-dom";

import { DashboardFilterCard } from "@/components/dashboard/DashboardFilterCard";
import { DashboardPanel } from "@/components/dashboard/DashboardPanel";
import { DashboardSkeleton } from "@/components/dashboard/DashboardSkeleton";
import { KpiSummaryCards } from "@/components/dashboard/KpiSummaryCards";
import { UrgentTicketsTable } from "@/components/dashboard/UrgentTicketsTable";
import { AreaLineChart } from "@/components/dashboard/charts/AreaLineChart";
import { DonutChart } from "@/components/dashboard/charts/DonutChart";
import { HorizontalBarChart } from "@/components/dashboard/charts/HorizontalBarChart";
import { StackedStatusChart } from "@/components/dashboard/charts/StackedStatusChart";
import { RequestErrorAlert } from "@/components/ui/RequestErrorAlert";
import {
  CHART_ACCENT,
  PRIORITY_CHART_COLORS,
  STATUS_CHART_COLORS,
} from "@/constants/dashboard";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { useTicketAnalytics } from "@/hooks/useTicketAnalytics";
import type { DateRangePreset } from "@/types/analytics";
import type { TicketPriority, TicketStatus } from "@/types/ticket";
import {
  inferGranularity,
  parseDashboardParams,
  presetToRange,
  toAnalyticsParams,
} from "@/utils/dashboardParams";
import { formatTicketPriority, formatTicketStatus } from "@/utils/format";

function formatPeriodLabel(isoDate: string, granularity: string): string {
  const date = new Date(`${isoDate}T00:00:00`);
  if (Number.isNaN(date.getTime())) {
    return isoDate;
  }
  if (granularity === "month") {
    return new Intl.DateTimeFormat(undefined, { month: "short" }).format(date);
  }
  if (granularity === "week") {
    return new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric" }).format(date);
  }
  return new Intl.DateTimeFormat(undefined, { weekday: "short" }).format(date);
}

export function DashboardPage() {
  useDocumentTitle("Dashboard");
  const [searchParams, setSearchParams] = useSearchParams();
  const filters = useMemo(() => parseDashboardParams(searchParams), [searchParams]);
  const analyticsParams = useMemo(() => toAnalyticsParams(filters), [filters]);
  const { data, loading, error, reload } = useTicketAnalytics(analyticsParams);

  const updateParams = useCallback(
    (updates: Record<string, string | string[] | null>) => {
      const next = new URLSearchParams(searchParams);
      for (const [key, value] of Object.entries(updates)) {
        next.delete(key);
        if (value === null) {
          continue;
        }
        if (Array.isArray(value)) {
          value.forEach((item) => next.append(key, item));
        } else {
          next.set(key, value);
        }
      }
      setSearchParams(next, { replace: true });
    },
    [searchParams, setSearchParams],
  );

  const handlePresetChange = useCallback(
    (preset: DateRangePreset) => {
      if (preset === "custom") {
        updateParams({
          range: "custom",
          start: filters.startDate,
          end: filters.endDate,
        });
        return;
      }
      const range = presetToRange(preset);
      updateParams({
        range: preset,
        start: range.startDate,
        end: range.endDate,
      });
    },
    [filters.endDate, filters.startDate, updateParams],
  );

  const handleCustomRangeChange = useCallback(
    (field: "start" | "end", value: string) => {
      updateParams({ range: "custom", [field]: value });
    },
    [updateParams],
  );

  const toggleFromList = useCallback(
    (key: "status" | "priority", value: TicketStatus | TicketPriority) => {
      const current =
        key === "status"
          ? filters.statuses
          : filters.priorities;
      const exists = current.includes(value as never);
      const next = exists
        ? current.filter((item) => item !== value)
        : [...current, value];
      updateParams({ [key]: next.length > 0 ? next : null });
    },
    [filters.priorities, filters.statuses, updateParams],
  );

  const chartLabels = useMemo(() => {
    if (!data) {
      return [];
    }
    return data.tickets_over_time.map((point) =>
      formatPeriodLabel(point.period_start, data.meta.granularity),
    );
  }, [data]);

  const isEmpty =
    data &&
    data.kpis.total_tickets === 0 &&
    data.tickets_over_time.every((point) => point.created === 0 && point.resolved === 0);

  return (
    <Box sx={{ width: "100%" }}>
      <Stack spacing={2}>
        <DashboardFilterCard
          preset={filters.preset}
          startDate={filters.startDate}
          endDate={filters.endDate}
          statuses={filters.statuses}
          priorities={filters.priorities}
          onPresetChange={handlePresetChange}
          onCustomRangeChange={handleCustomRangeChange}
          onToggleStatus={(status) => toggleFromList("status", status)}
          onTogglePriority={(priority) => toggleFromList("priority", priority)}
          onClearFilters={() => updateParams({ status: null, priority: null })}
        />

        {loading ? <DashboardSkeleton /> : null}

        {error ? (
          <RequestErrorAlert error={error} onRetry={() => void reload()} title="Dashboard unavailable" />
        ) : null}

        {!loading && !error && data ? (
          <Stack spacing={3}>
            <KpiSummaryCards kpis={data.kpis} />

            {isEmpty ? (
              <DashboardPanel title="No tickets in range" subtitle="Adjust the date range or filters.">
                <Typography variant="body2" color="text.secondary">
                  No tickets were created between {filters.startDate} and {filters.endDate} with the
                  current filters applied.
                </Typography>
              </DashboardPanel>
            ) : (
              <>
                <Grid container spacing={2}>
                  <Grid size={{ xs: 12, lg: 8 }}>
                    <DashboardPanel
                      title="Ticket velocity"
                      subtitle={`Grouped by ${data.meta.granularity} · ${inferGranularity(filters.startDate, filters.endDate)} buckets`}
                    >
                      <AreaLineChart
                        labels={chartLabels}
                        series={[
                          {
                            key: "created",
                            label: "Created",
                            color: CHART_ACCENT.created,
                            values: data.tickets_over_time.map((point) => point.created),
                          },
                          {
                            key: "resolved",
                            label: "Resolved (proxy)",
                            color: CHART_ACCENT.resolved,
                            values: data.tickets_over_time.map((point) => point.resolved),
                          },
                        ]}
                      />
                      <Typography variant="caption" color="text.secondary" sx={{ display: "block", mt: 1 }}>
                        Resolved counts use <code>updated_at</code> on resolved/closed tickets when no
                        status-history exists.
                      </Typography>
                    </DashboardPanel>
                  </Grid>
                  <Grid size={{ xs: 12, lg: 4 }}>
                    <DashboardPanel title="Status allocation" subtitle="Current status mix in range">
                      <DonutChart
                        centerValue={String(data.kpis.total_tickets)}
                        centerLabel="Total"
                        slices={data.by_status
                          .filter((bucket) => bucket.count > 0)
                          .map((bucket) => ({
                            id: bucket.status,
                            label: formatTicketStatus(bucket.status),
                            value: bucket.count,
                            color: STATUS_CHART_COLORS[bucket.status],
                          }))}
                      />
                    </DashboardPanel>
                  </Grid>

                  <Grid size={{ xs: 12, md: 6 }}>
                    <DashboardPanel title="Priority breakdown" subtitle="Volume by severity">
                      <HorizontalBarChart
                        items={data.by_priority.map((bucket) => ({
                          id: bucket.priority,
                          label: formatTicketPriority(bucket.priority),
                          value: bucket.count,
                          color: PRIORITY_CHART_COLORS[bucket.priority],
                          subtitle: `${bucket.percentage}%`,
                        }))}
                      />
                    </DashboardPanel>
                  </Grid>
                  <Grid size={{ xs: 12, md: 6 }}>
                    <DashboardPanel title="Priority × status" subtitle="Stacked distribution">
                      <StackedStatusChart
                        matrix={data.priority_status_matrix}
                        priorities={["critical", "high", "medium", "low"]}
                      />
                    </DashboardPanel>
                  </Grid>
                </Grid>

                <DashboardPanel
                  title="Live triage queue"
                  subtitle="High/critical and open tickets prioritized for review"
                >
                  <UrgentTicketsTable tickets={data.urgent_tickets} />
                </DashboardPanel>
              </>
            )}
          </Stack>
        ) : null}
      </Stack>
    </Box>
  );
}

export default DashboardPage;