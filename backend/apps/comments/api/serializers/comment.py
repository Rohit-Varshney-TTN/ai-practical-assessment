from __future__ import annotations

from rest_framework import serializers

from apps.comments.models import Comment
from apps.comments.services import add_comment
from apps.core.api.serializers.fields import APIDateTimeField
from apps.core.api.serializers.validators import validate_non_empty_text
from apps.core.constants import COMMENT_MAX_LENGTH
from apps.users.api.serializers.user import UserReadSerializer


class CommentReadSerializer(serializers.ModelSerializer):
    """Read representation matching the API ``Comment`` schema."""

    # Read the raw FK column (``ticket_id``) directly to avoid a per-comment
    # query for the related ticket when serializing lists.
    ticket_id = serializers.UUIDField(read_only=True)
    created_by = UserReadSerializer(read_only=True)
    created_at = APIDateTimeField(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "ticket_id", "message", "created_by", "created_at")
        read_only_fields = fields


class CommentCreateSerializer(serializers.Serializer):
    """Validate comment creation input and delegate persistence to services."""

    message = serializers.CharField(max_length=COMMENT_MAX_LENGTH)

    def validate_message(self, value: str) -> str:
        return validate_non_empty_text(value, field_name="message")

    def create(self, validated_data: dict) -> Comment:
        return add_comment(
            ticket_id=self.context["ticket_id"],
            message=validated_data["message"],
            created_by=self.context["created_by"],
        )
