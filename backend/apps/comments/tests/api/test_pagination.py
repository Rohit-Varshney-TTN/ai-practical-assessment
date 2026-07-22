from __future__ import annotations

import pytest
from django.urls import reverse
from rest_framework import status

from apps.comments.models import Comment
from apps.tickets.services import create_ticket


@pytest.mark.django_db
class TestCommentListPagination:
    def test_list_comments_supports_pagination(self, auth_client, alice) -> None:
        ticket = create_ticket(
            title="Comment pagination ticket",
            description="Description.",
            created_by=alice,
        )
        for index in range(3):
            Comment.objects.create(
                ticket=ticket,
                message=f"Comment {index}.",
                created_by=alice,
            )

        response = auth_client.get(
            reverse("ticket-comment-list", kwargs={"ticket_pk": ticket.id}),
            {"page_size": 2},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 3
        assert len(response.data["results"]) == 2
        assert response.data["next"] is not None
