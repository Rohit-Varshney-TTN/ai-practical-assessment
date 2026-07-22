from __future__ import annotations

import uuid

from django.db import models


class TimestampedModel(models.Model):
    """Abstract model with automatic created/updated timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    """Abstract model with a UUID primary key."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class BaseModel(UUIDModel, TimestampedModel):
    """
    Standard base for externally exposed entities.

    Combines UUID primary keys with audit timestamps per data-model conventions.
    """

    class Meta:
        abstract = True
