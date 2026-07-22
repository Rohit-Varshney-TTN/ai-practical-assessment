from __future__ import annotations

from django.db import transaction
from rest_framework import serializers

from apps.comments.api.serializers.comment import CommentReadSerializer
from apps.core.api.serializers.fields import APIDateTimeField
from apps.core.api.serializers.validators import validate_non_empty_text, validate_optional_non_empty_text
from apps.core.constants import DESCRIPTION_MAX_LENGTH, TITLE_MAX_LENGTH
from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.models import Ticket
from apps.tickets.services import assign_ticket, create_ticket, update_ticket
from apps.users.api.serializers.user import UserReadSerializer

_UNSET = object()


class TicketReadSerializer(serializers.ModelSerializer):
    """Read representation matching the API ``Ticket`` schema."""

    assigned_user = UserReadSerializer(source="assigned_to", read_only=True)
    created_by = UserReadSerializer(read_only=True)
    created_at = APIDateTimeField(read_only=True)
    updated_at = APIDateTimeField(read_only=True)

    class Meta:
        model = Ticket
        fields = (
            "id",
            "title",
            "description",
            "priority",
            "status",
            "assigned_user",
            "created_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class TicketDetailReadSerializer(TicketReadSerializer):
    """Ticket detail response with embedded comments."""

    comments = CommentReadSerializer(many=True, read_only=True)

    class Meta(TicketReadSerializer.Meta):
        fields = TicketReadSerializer.Meta.fields + ("comments",)


class TicketCreateSerializer(serializers.Serializer):
    """Validate ticket creation input and delegate persistence to services."""

    title = serializers.CharField(max_length=TITLE_MAX_LENGTH)
    description = serializers.CharField(max_length=DESCRIPTION_MAX_LENGTH)
    priority = serializers.ChoiceField(
        choices=TicketPriority.choices,
        required=False,
        default=TicketPriority.MEDIUM,
    )
    assigned_user_id = serializers.UUIDField(required=False, allow_null=True)

    def validate_title(self, value: str) -> str:
        return validate_non_empty_text(value, field_name="title")

    def validate_description(self, value: str) -> str:
        return validate_non_empty_text(value, field_name="description")

    def create(self, validated_data: dict) -> Ticket:
        created_by = self.context["created_by"]
        assignee_id = validated_data.pop("assigned_user_id", None)
        return create_ticket(
            title=validated_data["title"],
            description=validated_data["description"],
            priority=validated_data.get("priority", TicketPriority.MEDIUM),
            created_by=created_by,
            assignee_id=assignee_id,
        )


class TicketUpdateSerializer(serializers.Serializer):
    """Validate partial ticket updates and delegate persistence to services."""

    title = serializers.CharField(max_length=TITLE_MAX_LENGTH, required=False)
    description = serializers.CharField(max_length=DESCRIPTION_MAX_LENGTH, required=False)
    priority = serializers.ChoiceField(choices=TicketPriority.choices, required=False)
    assigned_user_id = serializers.UUIDField(required=False, allow_null=True)

    def validate_title(self, value: str | None) -> str | None:
        return validate_optional_non_empty_text(value, field_name="title")

    def validate_description(self, value: str | None) -> str | None:
        return validate_optional_non_empty_text(value, field_name="description")

    def validate(self, attrs: dict) -> dict:
        if "status" in self.initial_data:
            raise serializers.ValidationError(
                {"status": "Use the transition endpoint to change ticket status."}
            )

        if not attrs:
            raise serializers.ValidationError("At least one field must be provided.")

        return attrs

    def update(self, instance: Ticket, validated_data: dict) -> Ticket:
        assignee_id = validated_data.pop("assigned_user_id", _UNSET)

        update_kwargs: dict[str, str | TicketPriority] = {}
        for field_name in ("title", "description", "priority"):
            if field_name in validated_data:
                update_kwargs[field_name] = validated_data[field_name]

        # Assignment and field updates delegate to individually atomic services;
        # wrap them together so a partial update never leaves a half-applied change.
        with transaction.atomic():
            ticket = instance
            if assignee_id is not _UNSET:
                ticket = assign_ticket(ticket_id=ticket.id, assignee_id=assignee_id)
            if update_kwargs:
                ticket = update_ticket(ticket_id=ticket.id, **update_kwargs)

        return ticket


class TicketStatusTransitionSerializer(serializers.Serializer):
    """Validate status transition input and delegate to the workflow service."""

    status = serializers.ChoiceField(choices=TicketStatus.choices)

    def update(self, instance: Ticket, validated_data: dict) -> Ticket:
        from apps.tickets.services import change_ticket_status

        return change_ticket_status(
            ticket_id=instance.id,
            status=validated_data["status"],
        )

    def create(self, validated_data: dict) -> Ticket:
        raise NotImplementedError("Status transitions apply to an existing ticket.")
