"""Ticket list query parameter handling."""

from __future__ import annotations

from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter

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
