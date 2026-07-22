from __future__ import annotations

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.enums import UserRole
from apps.core.models import BaseModel
from apps.core.utils.validation import normalize_whitespace


class UserManager(BaseUserManager["User"]):
    """Manager for email-based user accounts."""

    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields,
    ) -> User:
        if not email:
            raise ValueError("The email address must be set.")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.full_clean()
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        password: str | None = None,
        **extra_fields,
    ) -> User:
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_active") is not True:
            raise ValueError("Superuser must have is_active=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, BaseModel):
    """
    Internal employee account used for authentication and ticket authorship.

    This model is the Django ``AUTH_USER_MODEL``. User lifecycle management via
  API is out of scope; records are loaded through the ``seed_data`` command.
    """

    email = models.EmailField(max_length=254, unique=True)
    first_name = models.CharField(max_length=150, blank=True, default="")
    last_name = models.CharField(max_length=150, blank=True, default="")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        db_table = "users"
        ordering = ["email"]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(email=""),
                name="chk_users_email_not_empty",
            ),
        ]

    def __str__(self) -> str:
        return self.email

    def has_perm(self, perm: str, obj: object | None = None) -> bool:
        """Active staff accounts have full access; this model has no granular perms."""
        return self.is_active and self.is_staff

    def has_perms(self, perm_list, obj: object | None = None) -> bool:
        return self.is_active and self.is_staff

    def has_module_perms(self, app_label: str) -> bool:
        return self.is_active and self.is_staff

    @property
    def full_name(self) -> str:
        return normalize_whitespace(f"{self.first_name} {self.last_name}")

    @property
    def role(self) -> UserRole:
        return UserRole.STAFF if self.is_staff else UserRole.USER

    def clean(self) -> None:
        super().clean()
        if self.email:
            self.email = self.email.strip().lower()

        if not self.email or not self.email.strip():
            raise ValidationError({"email": "Email must not be empty."})

    def save(self, *args, **kwargs) -> None:
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)
