"""Shared ticket list filtering for API views."""

from __future__ import annotations

from django.db.models import QuerySet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import ValidationError

from apps.tickets.api.filters import TicketFilterSet, TicketOrderingFilter
from apps.tickets.models import Ticket
from apps.tickets.selectors import list_tickets
from apps.users.models import User

LIST_SCOPE_ALL = "all"
LIST_SCOPE_MINE = "mine"
ALLOWED_LIST_SCOPES = frozenset({LIST_SCOPE_ALL, LIST_SCOPE_MINE})


def apply_ticket_list_scope(
    queryset: QuerySet[Ticket],
    *,
    user: User,
    scope: str | None,
) -> QuerySet[Ticket]:
    """
    Narrow list results for internal single-tenant usage.

    ``all`` — every ticket (default). ``mine`` — tickets created by ``user``.
    CSV export always applies the creator scope regardless of this parameter.
    """
    normalized = (scope or LIST_SCOPE_ALL).lower()
    if normalized not in ALLOWED_LIST_SCOPES:
        raise ValidationError({"scope": "Invalid scope. Use 'all' or 'mine'."})

    if normalized == LIST_SCOPE_MINE:
        return queryset.filter(created_by=user)
    return queryset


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
