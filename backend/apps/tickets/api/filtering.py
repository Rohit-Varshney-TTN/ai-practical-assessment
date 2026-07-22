"""Shared ticket list filtering for API views."""

from __future__ import annotations

from django.db.models import QuerySet
from django_filters.rest_framework import DjangoFilterBackend

from apps.tickets.api.filters import TicketFilterSet, TicketOrderingFilter
from apps.tickets.models import Ticket
from apps.tickets.selectors import list_tickets
from apps.users.models import User


class TicketListFilteringMixin:
    """Apply ticket list filters and ordering from query parameters."""

    filter_backends = (DjangoFilterBackend, TicketOrderingFilter)
    filterset_class = TicketFilterSet
    ordering_fields = ("created_at", "updated_at", "priority", "title")
    ordering = ("-created_at",)

    def filter_tickets_queryset(self, queryset: QuerySet[Ticket]) -> QuerySet[Ticket]:
        for backend in self.filter_backends:
            queryset = backend().filter_queryset(self.request, queryset, self)
        return queryset


def get_export_tickets_queryset(*, user: User, view: TicketListFilteringMixin) -> QuerySet[Ticket]:
    """
    Return tickets for CSV export.

    Applies the same search, filter, and ordering parameters as the list endpoint,
    always intersected with the authenticated user's creator scope (BR-09).
    """
    queryset = list_tickets().filter(created_by=user)
    return view.filter_tickets_queryset(queryset)
