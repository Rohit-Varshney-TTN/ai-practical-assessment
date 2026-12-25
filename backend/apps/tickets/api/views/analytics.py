"""Ticket analytics dashboard API."""

from __future__ import annotations

from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.api.responses import success_response
from apps.core.exceptions import ErrorCode
from apps.core.permissions import IsAuthenticatedAPIUser
from apps.tickets.api.serializers.analytics import (
    TicketAnalyticsQuerySerializer,
    TicketAnalyticsResponseSerializer,
    build_analytics_response,
)


class TicketAnalyticsView(APIView):
    """
    Aggregated metrics and chart series for the ticket dashboard.

    Tickets are scoped to those **created** within ``start_date`` … ``end_date``
    (inclusive). Resolution counts use ``updated_at`` on resolved/closed tickets
    as a proxy when no status-history table exists.
    """

    permission_classes = [IsAuthenticatedAPIUser]

    @extend_schema(
        tags=["Tickets"],
        summary="Ticket analytics dashboard",
        description=(
            "Return KPIs, time-series, breakdowns, and urgent tickets for the "
            "analytics dashboard. Supports date range, optional status/priority "
            "filters, and chart granularity."
        ),
        parameters=[
            OpenApiParameter(name="start_date", type=str, description="ISO date (YYYY-MM-DD)"),
            OpenApiParameter(name="end_date", type=str, description="ISO date (YYYY-MM-DD)"),
            OpenApiParameter(
                name="granularity",
                type=str,
                enum=["day", "week", "month"],
                description="Bucket size for tickets_over_time (default: day).",
            ),
            OpenApiParameter(
                name="status",
                type=str,
                many=True,
                description="Repeatable status filter (e.g. open, in_progress).",
            ),
            OpenApiParameter(
                name="priority",
                type=str,
                many=True,
                description="Repeatable priority filter.",
            ),
        ],
        responses={
            200: TicketAnalyticsResponseSerializer,
            400: OpenApiResponse(description=f"Invalid parameters (`{ErrorCode.VALIDATION_ERROR}`)."),
            401: OpenApiResponse(description=f"Unauthorized (`{ErrorCode.AUTHENTICATION_REQUIRED}`)."),
        },
    )
    def get(self, request: Request) -> Response:
        query_data = {
            "start_date": request.query_params.get("start_date"),
            "end_date": request.query_params.get("end_date"),
            "granularity": request.query_params.get("granularity"),
            "status": request.query_params.getlist("status"),
            "priority": request.query_params.getlist("priority"),
        }
        if not query_data["status"]:
            single_status = request.query_params.get("status")
            if single_status:
                query_data["status"] = [single_status]
        if not query_data["priority"]:
            single_priority = request.query_params.get("priority")
            if single_priority:
                query_data["priority"] = [single_priority]

        serializer = TicketAnalyticsQuerySerializer(data=query_data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data
        data = build_analytics_response(validated_params=validated, request=request)
        return success_response(data)