"""Assistant REST API views."""

from __future__ import annotations

from uuid import UUID

from asgiref.sync import async_to_sync
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.ai_assistant.api.serializers import (
    AssistantChatRequestSerializer,
    AssistantConfirmationSerializer,
)
from apps.ai_assistant.api.throttling import AssistantUserRateThrottle
from apps.ai_assistant.exceptions import (
    AssistantError,
    AssistantNotEnabledError,
    ConversationNotFoundError,
    LLMInvalidRequestError,
    PendingOperationExpiredError,
    PendingOperationNotFoundError,
)
from apps.ai_assistant.security.audit import (
    log_assistant_chat,
    log_assistant_confirmation,
)
from apps.ai_assistant.services.chat import get_assistant_chat_service
from apps.ai_assistant.services.confirmation import serialize_pending_operation
from apps.ai_assistant.services.health import build_health_status
from apps.core.api.responses import error_response, no_content_response, success_response
from apps.core.exceptions import ErrorCode
from apps.core.permissions import IsAuthenticatedAPIUser


def _assistant_error_response(exc: AssistantError, request: Request) -> Response:
    status_code = 400
    code = ErrorCode.UNPROCESSABLE_ENTITY
    if isinstance(exc, ConversationNotFoundError | PendingOperationNotFoundError):
        status_code = 404
        code = ErrorCode.NOT_FOUND
    elif isinstance(exc, PendingOperationExpiredError):
        status_code = 409
        code = ErrorCode.CONFLICT
    elif isinstance(exc, AssistantNotEnabledError):
        status_code = 503
        code = ErrorCode.INTERNAL_ERROR
    elif isinstance(exc, LLMInvalidRequestError):
        status_code = 400
        code = ErrorCode.VALIDATION_ERROR
    return error_response(
        code=code,
        message=exc.user_message,
        status_code=status_code,
        request_id=getattr(request, "request_id", None),
    )


def _serialize_turn(result) -> dict:  # noqa: ANN001
    """Public chat payload (no internal execution traces or tool arguments)."""
    payload = {
        "conversation_id": str(result.conversation_id),
        "response": result.response,
        "error_state": result.error_state,
        "citations": [item.model_dump() for item in result.citations],
        "pending_operation": (
            result.pending_operation.model_dump() if result.pending_operation else None
        ),
        "operation_outcome": (
            result.operation_outcome.model_dump() if result.operation_outcome else None
        ),
    }
    return payload


def _serialize_conversation_summary(conversation) -> dict:  # noqa: ANN001
    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "status": conversation.status,
        "updated_at": conversation.updated_at,
        "created_at": conversation.created_at,
        "has_pending_operation": conversation.pending_operation is not None,
        "pending_operation": serialize_pending_operation(conversation.pending_operation),
    }


class AssistantHealthView(APIView):
    permission_classes = [IsAuthenticatedAPIUser]

    @extend_schema(tags=["Assistant"])
    def get(self, request: Request) -> Response:
        return success_response(build_health_status().model_dump())


class AssistantChatView(APIView):
    permission_classes = [IsAuthenticatedAPIUser]
    throttle_classes = [AssistantUserRateThrottle]

    @extend_schema(tags=["Assistant"], request=AssistantChatRequestSerializer)
    def post(self, request: Request) -> Response:
        serializer = AssistantChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = get_assistant_chat_service()
        try:
            result = async_to_sync(service.send_message)(
                user=request.user,
                message=serializer.validated_data["message"],
                conversation_id=serializer.validated_data.get("conversation_id"),
            )
        except AssistantError as exc:
            return _assistant_error_response(exc, request)
        log_assistant_chat(
            user_id=request.user.id,
            conversation_id=result.conversation_id,
            intent=str(result.intent) if result.intent else None,
            outcomes=result.execution_outcomes,
            had_pending=result.pending_operation is not None,
        )
        return success_response(_serialize_turn(result))


class AssistantConversationListView(APIView):
    permission_classes = [IsAuthenticatedAPIUser]

    @extend_schema(tags=["Assistant"])
    def get(self, request: Request) -> Response:
        service = get_assistant_chat_service()
        conversations = service.list_conversations(user=request.user)
        data = [_serialize_conversation_summary(item) for item in conversations]
        return success_response(data)


class AssistantConversationDetailView(APIView):
    permission_classes = [IsAuthenticatedAPIUser]

    @extend_schema(tags=["Assistant"])
    def get(self, request: Request, conversation_id: UUID) -> Response:
        service = get_assistant_chat_service()
        try:
            conversation, messages = service.get_conversation_detail(
                user=request.user,
                conversation_id=conversation_id,
            )
        except AssistantError as exc:
            return _assistant_error_response(exc, request)

        return success_response(
            {
                **_serialize_conversation_summary(conversation),
                "messages": [
                    {
                        "id": str(message.id),
                        "role": message.role,
                        "content": message.content,
                        "created_at": message.created_at,
                        "referenced_ticket_ids": message.referenced_ticket_ids,
                    }
                    for message in messages
                ],
            },
        )

    @extend_schema(tags=["Assistant"])
    def delete(self, request: Request, conversation_id: UUID) -> Response:
        service = get_assistant_chat_service()
        try:
            service.delete_conversation(user=request.user, conversation_id=conversation_id)
        except AssistantError as exc:
            return _assistant_error_response(exc, request)
        return no_content_response()


class AssistantConfirmationView(APIView):
    permission_classes = [IsAuthenticatedAPIUser]
    throttle_classes = [AssistantUserRateThrottle]

    @extend_schema(tags=["Assistant"], request=AssistantConfirmationSerializer)
    def post(self, request: Request, conversation_id: UUID) -> Response:
        serializer = AssistantConfirmationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        approved = serializer.validated_data["decision"] == "approve"
        service = get_assistant_chat_service()
        try:
            result = async_to_sync(service.resolve_pending_operation)(
                user=request.user,
                conversation_id=conversation_id,
                approved=approved,
            )
        except AssistantError as exc:
            return _assistant_error_response(exc, request)
        log_assistant_confirmation(
            user_id=request.user.id,
            conversation_id=result.conversation_id,
            decision="approve" if approved else "reject",
            tool_name=result.operation_outcome.tool_name if result.operation_outcome else None,
            success=result.operation_outcome is not None and result.operation_outcome.status == "completed",
        )
        return success_response(_serialize_turn(result))