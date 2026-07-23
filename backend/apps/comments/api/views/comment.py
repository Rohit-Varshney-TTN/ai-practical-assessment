"""Comment REST API views."""

from __future__ import annotations

from uuid import UUID

from rest_framework import mixins, viewsets
from apps.comments.api.permissions import CanAccessTicketComments
from rest_framework.request import Request
from rest_framework.response import Response

from apps.comments.api.serializers import CommentCreateSerializer, CommentReadSerializer
from apps.comments.selectors import get_comments_for_ticket
from apps.core.api.pagination import StandardPagination
from apps.core.api.responses import created_response
from apps.tickets.exceptions import TicketNotFoundError
from apps.tickets.selectors import get_ticket_by_id


class TicketCommentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    """
    Nested comment endpoints for a single ticket.

    List reads via ``get_comments_for_ticket``. Create validates input and
    delegates to ``add_comment``. Ticket existence is verified before reads;
    writes rely on the service layer for the same check.
    """

    permission_classes = [CanAccessTicketComments]
    pagination_class = StandardPagination
    http_method_names = ("get", "post", "head", "options")

    def get_ticket_id(self) -> UUID:
        return UUID(str(self.kwargs["ticket_pk"]))

    def _ensure_ticket_exists(self) -> None:
        ticket_id = self.get_ticket_id()
        if get_ticket_by_id(ticket_id=ticket_id, prefetch_comments=False) is None:
            raise TicketNotFoundError(ticket_id=ticket_id)

    def get_queryset(self):
        self._ensure_ticket_exists()
        return get_comments_for_ticket(ticket_id=self.get_ticket_id())

    def get_serializer_class(self):
        if self.action == "create":
            return CommentCreateSerializer
        return CommentReadSerializer

    def get_serializer_context(self) -> dict:
        context = super().get_serializer_context()
        context["ticket_id"] = self.get_ticket_id()
        if self.request.user.is_authenticated:
            context["created_by"] = self.request.user
        return context

    def create(self, request: Request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.save()
        return created_response(
            CommentReadSerializer(comment, context=self.get_serializer_context()).data
        )
