"""Serializers for ticket analytics dashboard responses."""

from __future__ import annotations

from datetime import date, timedelta

from django.utils import timezone
from rest_framework import serializers

from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.api.serializers.ticket import TicketReadSerializer
from apps.tickets.selectors.analytics import Granularity, get_ticket_analytics


class TicketAnalyticsQuerySerializer(serializers.Serializer):
    """Validate dashboard query parameters."""

    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    granularity = serializers.ChoiceField(
        choices=["day", "week", "month"],
        required=False,
        default="day",
    )
    status = serializers.ListField(
        child=serializers.ChoiceField(choices=TicketStatus.choices),
        required=False,
        allow_empty=True,
    )
    priority = serializers.ListField(
        child=serializers.ChoiceField(choices=TicketPriority.choices),
        required=False,
        allow_empty=True,
    )

    def validate(self, attrs: dict) -> dict:
        today = timezone.localdate()
        start_date = attrs.get("start_date")
        end_date = attrs.get("end_date")

        if start_date is None and end_date is None:
            attrs["end_date"] = today
            attrs["start_date"] = today - timedelta(days=6)
        elif start_date is None or end_date is None:
            raise serializers.ValidationError(
                "Both start_date and end_date are required for a custom range."
            )
        else:
            attrs["start_date"] = start_date
            attrs["end_date"] = end_date

        if attrs["start_date"] > attrs["end_date"]:
            raise serializers.ValidationError("start_date must be on or before end_date.")

        max_span = timedelta(days=366)
        if attrs["end_date"] - attrs["start_date"] > max_span:
            raise serializers.ValidationError("Date range must not exceed 366 days.")

        return attrs


class AnalyticsKpiSerializer(serializers.Serializer):
    total_tickets = serializers.IntegerField()
    open_in_progress = serializers.IntegerField()
    resolved_closed = serializers.IntegerField()
    high_critical = serializers.IntegerField()
    avg_resolution_seconds = serializers.FloatField(allow_null=True)


class TimeSeriesPointSerializer(serializers.Serializer):
    period_start = serializers.DateField()
    created = serializers.IntegerField()
    resolved = serializers.IntegerField()


class StatusBucketSerializer(serializers.Serializer):
    status = serializers.CharField()
    count = serializers.IntegerField()
    percentage = serializers.FloatField()


class PriorityBucketSerializer(serializers.Serializer):
    priority = serializers.CharField()
    count = serializers.IntegerField()
    percentage = serializers.FloatField()


class MatrixCellSerializer(serializers.Serializer):
    priority = serializers.CharField()
    status = serializers.CharField()
    count = serializers.IntegerField()


class AnalyticsMetaSerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    granularity = serializers.CharField()


class TicketAnalyticsResponseSerializer(serializers.Serializer):
    """Shape of ``GET /api/v1/tickets/analytics/``."""

    kpis = AnalyticsKpiSerializer()
    tickets_over_time = TimeSeriesPointSerializer(many=True)
    by_status = StatusBucketSerializer(many=True)
    by_priority = PriorityBucketSerializer(many=True)
    priority_status_matrix = MatrixCellSerializer(many=True)
    urgent_tickets = TicketReadSerializer(many=True)
    meta = AnalyticsMetaSerializer()


def build_analytics_response(*, validated_params: dict, request) -> dict:
    """Run selectors and serialize analytics for the API view."""
    statuses = validated_params.get("status") or None
    priorities = validated_params.get("priority") or None
    granularity: Granularity = validated_params.get("granularity", "day")

    payload = get_ticket_analytics(
        start_date=validated_params["start_date"],
        end_date=validated_params["end_date"],
        granularity=granularity,
        statuses=[TicketStatus(value) for value in statuses] if statuses else None,
        priorities=[TicketPriority(value) for value in priorities] if priorities else None,
    )

    urgent_qs = payload.pop("urgent_tickets")
    urgent_tickets = TicketReadSerializer(
        urgent_qs,
        many=True,
        context={"request": request},
    ).data

    meta = payload.pop("meta")
    meta_serialized = {
        "start_date": meta["start_date"].isoformat()
        if isinstance(meta["start_date"], date)
        else meta["start_date"],
        "end_date": meta["end_date"].isoformat()
        if isinstance(meta["end_date"], date)
        else meta["end_date"],
        "granularity": meta["granularity"],
    }

    series = [
        {
            "period_start": point["period_start"].isoformat()
            if isinstance(point["period_start"], date)
            else point["period_start"],
            "created": point["created"],
            "resolved": point["resolved"],
        }
        for point in payload["tickets_over_time"]
    ]

    return {
        **payload,
        "tickets_over_time": series,
        "urgent_tickets": urgent_tickets,
        "meta": meta_serialized,
    }