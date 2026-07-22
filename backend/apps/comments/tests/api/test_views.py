from __future__ import annotations

import uuid

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.comments.models import Comment
from apps.core.enums import TicketStatus
from apps.core.exceptions import ErrorCode
from apps.tickets.services import change_ticket_status, create_ticket
from apps.users.models import User


class TicketCommentAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.bob = User.objects.create_user(
            email="bob@company.com",
            password="ChangeMe123!",
            first_name="Bob",
            last_name="Smith",
        )

    def setUp(self) -> None:
        self.client.force_authenticate(user=self.alice)
        self.ticket = create_ticket(
            title="VPN issue",
            description="Cannot connect.",
            created_by=self.alice,
        )

    def _comments_url(self, ticket_id=None) -> str:
        return reverse("ticket-comment-list", kwargs={"ticket_pk": ticket_id or self.ticket.id})

    def test_list_comments_returns_paginated_results(self) -> None:
        Comment.objects.create(
            ticket=self.ticket,
            message="First comment.",
            created_by=self.alice,
        )
        Comment.objects.create(
            ticket=self.ticket,
            message="Second comment.",
            created_by=self.bob,
        )

        response = self.client.get(self._comments_url())

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 2)
        self.assertEqual(response.data["results"][0]["message"], "First comment.")
        self.assertEqual(response.data["results"][1]["message"], "Second comment.")

    def test_list_comments_requires_authentication(self) -> None:
        self.client.force_authenticate(user=None)

        response = self.client.get(self._comments_url())

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data["error"]["code"], ErrorCode.AUTHENTICATION_REQUIRED)

    def test_list_comments_for_missing_ticket_returns_not_found(self) -> None:
        response = self.client.get(self._comments_url(ticket_id=uuid.uuid4()))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["error"]["code"], ErrorCode.NOT_FOUND)

    def test_create_comment_returns_comment(self) -> None:
        response = self.client.post(
            self._comments_url(),
            {"message": "Restarted the VPN client."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["ticket_id"], str(self.ticket.id))
        self.assertEqual(response.data["message"], "Restarted the VPN client.")
        self.assertEqual(response.data["created_by"]["email"], "alice@company.com")

    def test_create_comment_on_closed_ticket_is_allowed(self) -> None:
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.CLOSED)

        response = self.client.post(
            self._comments_url(),
            {"message": "Closing note."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["message"], "Closing note.")

    def test_create_comment_rejects_blank_message(self) -> None:
        response = self.client.post(
            self._comments_url(),
            {"message": "   "},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_create_comment_for_missing_ticket_returns_not_found(self) -> None:
        response = self.client.post(
            self._comments_url(ticket_id=uuid.uuid4()),
            {"message": "Orphan comment."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["error"]["code"], ErrorCode.NOT_FOUND)
