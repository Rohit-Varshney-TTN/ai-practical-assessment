"""Assistant REST API tests."""

from __future__ import annotations

import pytest
from django.urls import reverse
from rest_framework import status

from apps.ai_assistant.models import AssistantConversation
from apps.users.services.auth import issue_token_pair


@pytest.mark.django_db
class TestAssistantAPI:
    def test_chat_requires_authentication(self, api_client) -> None:
        response = api_client.post(
            reverse("assistant-chat"),
            {"message": "What is the SLA policy?"},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_chat_returns_response(self, jwt_client) -> None:
        response = jwt_client.post(
            reverse("assistant-chat"),
            {"message": "What is the SLA policy?"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        assert "conversation_id" in response.data
        assert "response" in response.data

    def test_conversation_list_scoped_to_user(self, jwt_client, alice, bob, api_client) -> None:
        jwt_client.post(
            reverse("assistant-chat"),
            {"message": "Hello assistant"},
            format="json",
        )
        bob_tokens = issue_token_pair(user=bob)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {bob_tokens['access']}")
        response = api_client.get(reverse("assistant-conversation-list"))
        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

    def test_conversation_detail_forbidden_for_other_user(
        self,
        jwt_client,
        alice,
        bob,
        api_client,
    ) -> None:
        created = jwt_client.post(
            reverse("assistant-chat"),
            {"message": "Private thread"},
            format="json",
        )
        conversation_id = created.data["conversation_id"]

        bob_tokens = issue_token_pair(user=bob)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {bob_tokens['access']}")
        response = api_client.get(
            reverse("assistant-conversation-detail", kwargs={"conversation_id": conversation_id}),
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_conversation(self, jwt_client) -> None:
        created = jwt_client.post(
            reverse("assistant-chat"),
            {"message": "Delete me"},
            format="json",
        )
        conversation_id = created.data["conversation_id"]
        response = jwt_client.delete(
            reverse("assistant-conversation-detail", kwargs={"conversation_id": conversation_id}),
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not AssistantConversation.objects.filter(pk=conversation_id).exists()

    def test_confirmation_reject_without_pending(self, jwt_client) -> None:
        created = jwt_client.post(
            reverse("assistant-chat"),
            {"message": "Hi"},
            format="json",
        )
        response = jwt_client.post(
            reverse(
                "assistant-confirmation",
                kwargs={"conversation_id": created.data["conversation_id"]},
            ),
            {"decision": "reject"},
            format="json",
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_create_ticket_preview_and_confirm(self, jwt_client) -> None:
        preview = jwt_client.post(
            reverse("assistant-chat"),
            {
                "message": (
                    "Create a ticket for VPN outage - "
                    "Corporate VPN has been down since 8am for all users."
                ),
            },
            format="json",
        )
        assert preview.status_code == status.HTTP_200_OK
        assert preview.data.get("pending_operation") is not None
        conversation_id = preview.data["conversation_id"]

        confirmed = jwt_client.post(
            reverse(
                "assistant-confirmation",
                kwargs={"conversation_id": conversation_id},
            ),
            {"decision": "approve"},
            format="json",
        )
        assert confirmed.status_code == status.HTTP_200_OK
        assert confirmed.data.get("operation_outcome") is not None

    def test_confirmation_reject_cancels_pending_operation(self, jwt_client) -> None:
        preview = jwt_client.post(
            reverse("assistant-chat"),
            {
                "message": (
                    "Create a ticket: VPN login fails - "
                    "Users cannot connect to corporate VPN since this morning."
                ),
            },
            format="json",
        )
        assert preview.status_code == status.HTTP_200_OK
        assert preview.data.get("pending_operation") is not None
        conversation_id = preview.data["conversation_id"]

        rejected = jwt_client.post(
            reverse(
                "assistant-confirmation",
                kwargs={"conversation_id": conversation_id},
            ),
            {"decision": "reject"},
            format="json",
        )
        assert rejected.status_code == status.HTTP_200_OK
        assert rejected.data.get("pending_operation") is None
        assert "cancelled" in rejected.data["response"].lower()