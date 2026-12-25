"""Ticket REST API views."""

from __future__ import annotations

from uuid import UUID

from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from apps.tickets.api.permissions import CanAccessTicket
from rest_framework.request import Request
from rest_framework.response import Response

from apps.core.api.pagination import StandardPagination
from apps.core.api.responses import created_response, success_response
from apps.tickets.api.filtering import TicketListFilteringMixin, apply_ticket_list_scope
from apps.tickets.api.serializers import (
    TicketCreateSerializer,
    TicketDetailReadSerializer,
    TicketReadSerializer,
    TicketStatusTransitionSerializer,
    TicketUpdateSerializer,
)
from apps.tickets.exceptions import TicketNotFoundError
from apps.tickets.models import Ticket
from apps.tickets.selectors import get_ticket_by_id, list_tickets


class TicketViewSet(
    TicketListFilteringMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """
    Ticket collection and detail endpoints.

  List and retrieve delegate to selectors. Create and update validate input via
    serializers and delegate persistence to services. Ticket deletion is not
    supported in v1 — use the cancelled workflow status instead.
    """

    permission_classes = [CanAccessTicket]
    pagination_class = StandardPagination
    http_method_names = ("get", "post", "patch", "head", "options")

    def get_queryset(self):
        queryset = list_tickets()
        if self.action == "list":
            queryset = apply_ticket_list_scope(
                queryset,
                user=self.request.user,
                scope=self.request.query_params.get("scope"),
            )
        return self.filter_tickets_queryset(queryset)

    def get_object(self) -> Ticket:
        ticket_id = UUID(str(self.kwargs["pk"]))
        prefetch_comments = self.action == "retrieve"
        ticket = get_ticket_by_id(ticket_id=ticket_id, prefetch_comments=prefetch_comments)
        if ticket is None:
            raise TicketNotFoundError(ticket_id=ticket_id)
        return ticket

    def get_serializer_class(self):
        if self.action == "create":
            return TicketCreateSerializer
        if self.action in ("update", "partial_update"):
            return TicketUpdateSerializer
        if self.action == "retrieve":
            return TicketDetailReadSerializer
        return TicketReadSerializer

    def get_serializer_context(self) -> dict:
        context = super().get_serializer_context()
        if self.request.user.is_authenticated:
            context["created_by"] = self.request.user
        return context

    def create(self, request: Request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()
        return created_response(
            TicketReadSerializer(ticket, context=self.get_serializer_context()).data
        )

    def partial_update(self, request: Request, *args, **kwargs) -> Response:
        ticket = self.get_object()
        serializer = self.get_serializer(ticket, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()
        refreshed = get_ticket_by_id(ticket_id=ticket.id, prefetch_comments=False)
        if refreshed is None:
            raise TicketNotFoundError(ticket_id=ticket.id)
        return success_response(
            TicketReadSerializer(refreshed, context=self.get_serializer_context()).data
        )

    def update(self, request: Request, *args, **kwargs) -> Response:
        kwargs["partial"] = True
        return self.partial_update(request, *args, **kwargs)

    @action(detail=True, methods=["post"], url_path="transition")
    def transition(self, request: Request, *args, **kwargs) -> Response:
        """Change a ticket's workflow status via the state machine (FR-15–FR-19)."""
        ticket = self.get_object()
        serializer = TicketStatusTransitionSerializer(ticket, data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = serializer.save()
        refreshed = get_ticket_by_id(ticket_id=updated.id, prefetch_comments=False)
        if refreshed is None:
            raise TicketNotFoundError(ticket_id=updated.id)
        return success_response(
            TicketReadSerializer(refreshed, context=self.get_serializer_context()).data
        )
