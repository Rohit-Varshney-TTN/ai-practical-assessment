"""Abstract base models shared across domain apps."""

from apps.core.models.base import BaseModel, TimestampedModel, UUIDModel

__all__ = [
    "BaseModel",
    "TimestampedModel",
    "UUIDModel",
]
