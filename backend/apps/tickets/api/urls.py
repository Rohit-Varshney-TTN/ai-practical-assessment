"""API URL routes for the tickets app."""

from __future__ import annotations

from django.urls import URLPattern, URLResolver, include, path
from rest_framework.routers import DefaultRouter

from apps.comments.api.views import TicketCommentViewSet
from apps.tickets.api.views import TicketExportView, TicketViewSet

router = DefaultRouter()
router.register("tickets", TicketViewSet, basename="ticket")

urlpatterns: list[URLPattern | URLResolver] = [
    path("tickets/export/", TicketExportView.as_view(), name="ticket-export"),
    path("", include(router.urls)),
    path(
        "tickets/<uuid:ticket_pk>/comments/",
        TicketCommentViewSet.as_view({"get": "list", "post": "create"}),
        name="ticket-comment-list",
    ),
]
