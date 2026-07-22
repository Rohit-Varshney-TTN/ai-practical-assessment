from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.constants import DESCRIPTION_MAX_LENGTH, TITLE_MAX_LENGTH
from apps.core.enums import TicketPriority, TicketStatus
from apps.core.models import BaseModel
from apps.core.utils.validation import normalize_whitespace


class Ticket(BaseModel):
    """
    Internal support request with workflow state, priority, and assignment.

    Workflow transitions and terminal-state edit rules are enforced in the
    service layer, not on the model.
    """

    title = models.CharField(max_length=TITLE_MAX_LENGTH)
    description = models.TextField()
    priority = models.CharField(
        max_length=20,
        choices=TicketPriority.choices,
        default=TicketPriority.MEDIUM,
    )
    status = models.CharField(
        max_length=20,
        choices=TicketStatus.choices,
        default=TicketStatus.OPEN,
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
        db_column="assigned_user_id",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_tickets",
        db_column="created_by_id",
    )

    class Meta:
        db_table = "tickets"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"], name="idx_tickets_status"),
            models.Index(fields=["priority"], name="idx_tickets_priority"),
            models.Index(fields=["created_by"], name="idx_tickets_created_by_id"),
            models.Index(fields=["assigned_to"], name="idx_tickets_assigned_user_id"),
            models.Index(fields=["-created_at"], name="idx_tickets_created_at"),
            models.Index(fields=["status", "priority"], name="idx_tickets_status_priority"),
            models.Index(fields=["title"], name="idx_tickets_title"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(title=""),
                name="chk_tickets_title_not_empty",
            ),
            models.CheckConstraint(
                condition=~models.Q(description=""),
                name="chk_tickets_description_not_empty",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.title} ({self.get_status_display()})"

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}

        if self.title is not None:
            self.title = normalize_whitespace(self.title)
            if not self.title:
                errors["title"] = "Title must not be empty."
            elif len(self.title) > TITLE_MAX_LENGTH:
                errors["title"] = f"Title must not exceed {TITLE_MAX_LENGTH} characters."

        if self.description is not None:
            self.description = normalize_whitespace(self.description)
            if not self.description:
                errors["description"] = "Description must not be empty."
            elif len(self.description) > DESCRIPTION_MAX_LENGTH:
                errors["description"] = (
                    f"Description must not exceed {DESCRIPTION_MAX_LENGTH} characters."
                )

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs) -> None:
        if self.title:
            self.title = normalize_whitespace(self.title)
        if self.description:
            self.description = normalize_whitespace(self.description)
        super().save(*args, **kwargs)
