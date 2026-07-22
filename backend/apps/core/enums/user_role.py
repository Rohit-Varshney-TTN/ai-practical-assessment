from __future__ import annotations

from django.db import models


class UserRole(models.TextChoices):
    """
    Application roles for authorization checks.

    v1 uses a flat permission model (DD-02); ``STAFF`` maps to Django's
    ``is_staff`` flag for admin access. ``USER`` is the default for all
    authenticated internal users.
    """

    USER = "user", "User"
    STAFF = "staff", "Staff"

    @classmethod
    def default(cls) -> UserRole:
        return cls.USER
