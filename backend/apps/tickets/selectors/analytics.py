"""
Read-only aggregations for the ticket analytics dashboard.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Literal, TypedDict
from django.db.models import (
    Avg,
    Case,
    Count,
    ExpressionWrapper,
    F,
    IntegerField,
    Q,
    QuerySet,
    Value,
    When,
)
from django.db.models.fields import DurationField
from django.db.models.functions import TruncDate, TruncMonth, TruncWeek
from django.utils import timezone

from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.models import Ticket
from apps.tickets.selectors.ticket import list_tickets

Granularity = Literal["day", "week", "month"]

_RESOLVED_STATUSES = (TicketStatus.RESOLVED, TicketStatus.CLOSED)
_OPEN_IN_PROGRESS_STATUSES = (TicketStatus.OPEN, TicketStatus.IN_PROGRESS)
_HIGH_CRITICAL_PRIORITIES = (TicketPriority.HIGH, TicketPriority.CRITICAL)

_PRIORITY_RANK = Case(
    When(priority=TicketPriority.CRITICAL, then=Value(4)),
    When(priority=TicketPriority.HIGH, then=Value(3)),
    When(priority=TicketPriority.MEDIUM, then=Value(2)),
    When(priority=TicketPriority.LOW, then=Value(1)),
    default=Value(0),
    output_field=IntegerField(),
)


class StatusBucket(TypedDict):
    status: str
    count: int
    percentage: float


class PriorityBucket(TypedDict):
    priority: str
    count: int
    percentage: float


class TimeSeriesPoint(TypedDict):
    period_start: date
    created: int
    resolved: int


class MatrixCell(TypedDict):
    priority: str
    status: str
    count: int


@dataclass(frozen=True)
class AnalyticsKpis:
    total_tickets: int
    open_in_progress: int
    resolved_closed: int
    high_critical: int
    avg_resolution_seconds: float | None


def _aware_range(*, start_date: date, end_date: date) -> tuple[datetime, datetime]:
    start_dt = timezone.make_aware(datetime.combine(start_date, time.min))
    end_dt = timezone.make_aware(datetime.combine(end_date, time.max))
    return start_dt, end_dt


def _trunc_for_granularity(*, granularity: Granularity):
    if granularity == "week":
        return TruncWeek
    if granularity == "month":
        return TruncMonth
    return TruncDate


def filter_tickets_for_analytics(
    *,
    start_date: date,
    end_date: date,
    statuses: list[TicketStatus] | None = None,
    priorities: list[TicketPriority] | None = None,
) -> QuerySet[Ticket]:
    """Tickets created within the inclusive date window, with optional facet filters."""
    start_dt, end_dt = _aware_range(start_date=start_date, end_date=end_date)
    queryset = list_tickets().filter(created_at__gte=start_dt, created_at__lte=end_dt)

    if statuses:
        queryset = queryset.filter(status__in=statuses)
    if priorities:
        queryset = queryset.filter(priority__in=priorities)

    return queryset


def compute_analytics_kpis(*, queryset: QuerySet[Ticket]) -> AnalyticsKpis:
    total = queryset.count()
    open_in_progress = queryset.filter(status__in=_OPEN_IN_PROGRESS_STATUSES).count()
    resolved_closed = queryset.filter(status__in=_RESOLVED_STATUSES).count()
    high_critical = queryset.filter(priority__in=_HIGH_CRITICAL_PRIORITIES).count()

    duration_expr = ExpressionWrapper(
        F("updated_at") - F("created_at"),
        output_field=DurationField(),
    )
    avg_duration = (
        queryset.filter(status__in=_RESOLVED_STATUSES)
        .aggregate(avg=Avg(duration_expr))
        .get("avg")
    )
    avg_seconds: float | None = None
    if avg_duration is not None:
        avg_seconds = avg_duration.total_seconds()

    return AnalyticsKpis(
        total_tickets=total,
        open_in_progress=open_in_progress,
        resolved_closed=resolved_closed,
        high_critical=high_critical,
        avg_resolution_seconds=avg_seconds,
    )


def _percentage(count: int, total: int) -> float:
    if total <= 0:
        return 0.0
    return round((count / total) * 100.0, 1)


def compute_status_breakdown(*, queryset: QuerySet[Ticket]) -> list[StatusBucket]:
    total = queryset.count()
    counts = {
        row["status"]: row["count"]
        for row in queryset.values("status").annotate(count=Count("id"))
    }
    return [
        {
            "status": status.value,
            "count": counts.get(status.value, 0),
            "percentage": _percentage(counts.get(status.value, 0), total),
        }
        for status in TicketStatus
    ]


def compute_priority_breakdown(*, queryset: QuerySet[Ticket]) -> list[PriorityBucket]:
    total = queryset.count()
    counts = {
        row["priority"]: row["count"]
        for row in queryset.values("priority").annotate(count=Count("id"))
    }
    return [
        {
            "priority": priority.value,
            "count": counts.get(priority.value, 0),
            "percentage": _percentage(counts.get(priority.value, 0), total),
        }
        for priority in TicketPriority
    ]


def compute_priority_status_matrix(*, queryset: QuerySet[Ticket]) -> list[MatrixCell]:
    rows = (
        queryset.values("priority", "status")
        .annotate(count=Count("id"))
        .order_by("priority", "status")
    )
    return [
        {
            "priority": str(row["priority"]),
            "status": str(row["status"]),
            "count": int(row["count"]),
        }
        for row in rows
    ]


def _iter_period_starts(
    *,
    start_date: date,
    end_date: date,
    granularity: Granularity,
) -> list[date]:
    periods: list[date] = []
    current = start_date

    if granularity == "month":
        current = current.replace(day=1)
        while current <= end_date:
            periods.append(current)
            if current.month == 12:
                current = current.replace(year=current.year + 1, month=1, day=1)
            else:
                current = current.replace(month=current.month + 1, day=1)
        return periods

    if granularity == "week":
        current = current - timedelta(days=current.weekday())
        while current <= end_date:
            periods.append(current)
            current += timedelta(weeks=1)
        return periods

    while current <= end_date:
        periods.append(current)
        current += timedelta(days=1)
    return periods


def compute_tickets_over_time(
    *,
    queryset: QuerySet[Ticket],
    start_date: date,
    end_date: date,
    granularity: Granularity,
) -> list[TimeSeriesPoint]:
    trunc = _trunc_for_granularity(granularity=granularity)
    start_dt, end_dt = _aware_range(start_date=start_date, end_date=end_date)

    created_map: dict[date, int] = {}
    for row in (
        queryset.annotate(period=trunc("created_at"))
        .values("period")
        .annotate(count=Count("id"))
        .order_by("period")
    ):
        period = row["period"]
        if period is not None:
            created_map[period.date() if isinstance(period, datetime) else period] = row["count"]

    resolved_map: dict[date, int] = {}
    resolved_qs = queryset.filter(status__in=_RESOLVED_STATUSES).filter(
        updated_at__gte=start_dt,
        updated_at__lte=end_dt,
    )
    for row in (
        resolved_qs.annotate(period=trunc("updated_at"))
        .values("period")
        .annotate(count=Count("id"))
        .order_by("period")
    ):
        period = row["period"]
        if period is not None:
            key = period.date() if isinstance(period, datetime) else period
            resolved_map[key] = row["count"]

    series: list[TimeSeriesPoint] = []
    for period_start in _iter_period_starts(
        start_date=start_date,
        end_date=end_date,
        granularity=granularity,
    ):
        created = created_map.get(period_start, 0)
        resolved = resolved_map.get(period_start, 0)
        if granularity != "day":
            created = sum(
                count
                for key, count in created_map.items()
                if _period_contains(granularity=granularity, period_start=period_start, key=key)
            )
            resolved = sum(
                count
                for key, count in resolved_map.items()
                if _period_contains(granularity=granularity, period_start=period_start, key=key)
            )
        series.append(
            {
                "period_start": period_start,
                "created": created,
                "resolved": resolved,
            }
        )
    return series


def _period_contains(*, granularity: Granularity, period_start: date, key: date) -> bool:
    if granularity == "day":
        return key == period_start
    if granularity == "week":
        week_start = key - timedelta(days=key.weekday())
        return week_start == period_start
    if key.year == period_start.year and key.month == period_start.month:
        return True
    return False


def list_urgent_tickets(*, queryset: QuerySet[Ticket], limit: int = 10) -> QuerySet[Ticket]:
    """
    High-signal tickets for triage: urgent priorities first, then newest.

    Includes high/critical priorities and open tickets regardless of priority.
    """
    return (
        queryset.filter(
            Q(priority__in=_HIGH_CRITICAL_PRIORITIES) | Q(status=TicketStatus.OPEN)
        )
        .annotate(priority_rank=_PRIORITY_RANK)
        .order_by("-priority_rank", "-created_at")[:limit]
    )


def get_ticket_analytics(
    *,
    start_date: date,
    end_date: date,
    granularity: Granularity = "day",
    statuses: list[TicketStatus] | None = None,
    priorities: list[TicketPriority] | None = None,
    urgent_limit: int = 10,
) -> dict[str, object]:
    """Assemble the full analytics payload for the dashboard API."""
    queryset = filter_tickets_for_analytics(
        start_date=start_date,
        end_date=end_date,
        statuses=statuses,
        priorities=priorities,
    )
    kpis = compute_analytics_kpis(queryset=queryset)

    return {
        "kpis": {
            "total_tickets": kpis.total_tickets,
            "open_in_progress": kpis.open_in_progress,
            "resolved_closed": kpis.resolved_closed,
            "high_critical": kpis.high_critical,
            "avg_resolution_seconds": kpis.avg_resolution_seconds,
        },
        "tickets_over_time": compute_tickets_over_time(
            queryset=queryset,
            start_date=start_date,
            end_date=end_date,
            granularity=granularity,
        ),
        "by_status": compute_status_breakdown(queryset=queryset),
        "by_priority": compute_priority_breakdown(queryset=queryset),
        "priority_status_matrix": compute_priority_status_matrix(queryset=queryset),
        "urgent_tickets": list_urgent_tickets(queryset=queryset, limit=urgent_limit),
        "meta": {
            "start_date": start_date,
            "end_date": end_date,
            "granularity": granularity,
        },
    }