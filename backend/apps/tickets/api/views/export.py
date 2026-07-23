"""Ticket CSV export API view."""

from __future__ import annotations

from django.http import StreamingHttpResponse
from apps.core.permissions import IsAuthenticatedAPIUser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.tickets.api.filtering import TicketListFilteringMixin, get_export_tickets_queryset
from apps.tickets.services.export import export_filename, iter_ticket_csv_rows


class TicketExportView(TicketListFilteringMixin, APIView):
    """
    Download a CSV export of tickets.

    Accepts the same query parameters as ticket list search, filters, and
    ordering. Export scope is always limited to tickets created by the
    authenticated user (BR-09).
    """

    permission_classes = [IsAuthenticatedAPIUser]

    def get(self, request: Request, *args, **kwargs) -> Response:
        queryset = get_export_tickets_queryset(user=request.user, view=self)
        response = StreamingHttpResponse(
            iter_ticket_csv_rows(queryset=queryset),
            content_type="text/csv",
        )
        response["Content-Disposition"] = (
            f'attachment; filename="{export_filename()}"'
        )
        return response
