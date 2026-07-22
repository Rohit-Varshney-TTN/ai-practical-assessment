"""Ticket list query parameter handling."""

from __future__ import annotations

from uuid import UUID

import django_filters
from django.db.models import Case, IntegerField, QuerySet, Value, When
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter

from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.models import Ticket
from apps.tickets.selectors import (
    apply_description_search,
    apply_ticket_text_search,
    apply_title_search,
)
from apps.users.selectors import get_user_by_id

ALLOWED_ORDERING: frozenset[str] = frozenset(
    {
        "created_at",
        "-created_at",
        "updated_at",
        "-updated_at",
        "priority",
        "-priority",
        "title",
        "-title",
    }
)


# Order priority by severity (low → critical) rather than alphabetically, so
# ``?ordering=priority`` reflects urgency instead of lexical order.
_PRIORITY_RANK = Case(
    *[When(priority=member.value, then=Value(member.sort_order)) for member in TicketPriority],
    default=Value(0),
    output_field=IntegerField(),
)


class TicketOrderingFilter(OrderingFilter):
    """Restrict ticket list ordering to API-contract values."""

    ordering_param = "ordering"

    def get_ordering(self, request, queryset, view):
        params = request.query_params.get(self.ordering_param)
        if params is None:
            return super().get_ordering(request, queryset, view)

        ordering = [piece.strip() for piece in params.split(",") if piece.strip()]
        for field in ordering:
            if field not in ALLOWED_ORDERING:
                raise ValidationError(
                    {self.ordering_param: f"Invalid ordering value: {field}."}
                )

        return ordering

    def filter_queryset(self, request, queryset, view):
        ordering = self.get_ordering(request, queryset, view)
        if not ordering:
            return queryset

        if any(field.lstrip("-") == "priority" for field in ordering):
            queryset = queryset.annotate(priority_rank=_PRIORITY_RANK)
            ordering = [field.replace("priority", "priority_rank") for field in ordering]

        return queryset.order_by(*ordering)


class TicketFilterSet(django_filters.FilterSet):
    """
    Ticket list filters backed by reusable selector helpers.

    Query parameters are combined with logical AND. Search parameters narrow the
    current queryset without issuing separate database round-trips per concern.
    """

    search = django_filters.CharFilter(method="filter_search")
    title = django_filters.CharFilter(method="filter_title")
    description = django_filters.CharFilter(method="filter_description")
    status = django_filters.ChoiceFilter(choices=TicketStatus.choices)
    priority = django_filters.ChoiceFilter(choices=TicketPriority.choices)
    assigned_user = django_filters.UUIDFilter(method="filter_assigned_user")
    created_by = django_filters.UUIDFilter(method="filter_created_by")

    class Meta:
        model = Ticket
        fields: list[str] = []

    @staticmethod
    def filter_search(queryset: QuerySet[Ticket], _name: str, value: str) -> QuerySet[Ticket]:
        return apply_ticket_text_search(queryset=queryset, query=value)

    @staticmethod
    def filter_title(queryset: QuerySet[Ticket], _name: str, value: str) -> QuerySet[Ticket]:
        return apply_title_search(queryset=queryset, query=value)

    @staticmethod
    def filter_description(
        queryset: QuerySet[Ticket],
        _name: str,
        value: str,
    ) -> QuerySet[Ticket]:
        return apply_description_search(queryset=queryset, query=value)

    @staticmethod
    def filter_assigned_user(
        queryset: QuerySet[Ticket],
        _name: str,
        value: UUID,
    ) -> QuerySet[Ticket]:
        TicketFilterSet._ensure_user_exists(user_id=value, field_name="assigned_user")
        return queryset.filter(assigned_to_id=value)

    @staticmethod
    def filter_created_by(
        queryset: QuerySet[Ticket],
        _name: str,
        value: UUID,
    ) -> QuerySet[Ticket]:
        TicketFilterSet._ensure_user_exists(user_id=value, field_name="created_by")
        return queryset.filter(created_by_id=value)

    @staticmethod
    def _ensure_user_exists(*, user_id: UUID, field_name: str) -> None:
        if get_user_by_id(user_id=user_id, active_only=False) is None:
            raise ValidationError({field_name: "User does not exist."})
