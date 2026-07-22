from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.constants import COMMENT_MAX_LENGTH
from apps.core.models import UUIDModel
from apps.core.utils.validation import normalize_whitespace


class Comment(UUIDModel):
    """
    Collaboration message attached to a support ticket.

    Comments cannot exist without a parent ticket (CASCADE delete). Terminal-ticket
    comment rules are enforced in the service layer.
    """

    ticket = models.ForeignKey(
        "tickets.Ticket",
        on_delete=models.CASCADE,
        related_name="comments",
        db_column="ticket_id",
    )
    message = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="authored_comments",
        db_column="created_by_id",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "comments"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["ticket"], name="idx_comments_ticket_id"),
            models.Index(
                fields=["ticket", "created_at"],
                name="idx_comments_ticket_created",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(message=""),
                name="chk_comments_message_not_empty",
            ),
        ]

    def __str__(self) -> str:
        preview = self.message[:50] + "..." if len(self.message) > 50 else self.message
        return f"Comment on {self.ticket_id}: {preview}"

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}

        if self.message is not None:
            self.message = normalize_whitespace(self.message)
            if not self.message:
                errors["message"] = "Message must not be empty."
            elif len(self.message) > COMMENT_MAX_LENGTH:
                errors["message"] = f"Message must not exceed {COMMENT_MAX_LENGTH} characters."

        if self.ticket_id is None and self.ticket is None:
            errors["ticket"] = "A comment must belong to a ticket."

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs) -> None:
        if self.message:
            self.message = normalize_whitespace(self.message)
        super().save(*args, **kwargs)
