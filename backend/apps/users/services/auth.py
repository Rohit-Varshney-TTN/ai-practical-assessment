"""Authentication services — credential verification and token lifecycle."""

from __future__ import annotations

from django.conf import settings
from django.contrib.auth import authenticate
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.exceptions import AuthenticationFailedError, AuthenticationRequiredError
from apps.users.models import User

_INVALID_CREDENTIALS_MESSAGE = "Invalid email or password."


def authenticate_user(*, email: str, password: str) -> User:
    """
    Verify email/password credentials for an active user.

    Raises ``AuthenticationFailedError`` with a generic message when credentials
    are invalid or the account is inactive (no user enumeration).
    """
    normalized_email = email.strip().lower()
    user = authenticate(username=normalized_email, password=password)
    if user is None or not user.is_active:
        raise AuthenticationFailedError(message=_INVALID_CREDENTIALS_MESSAGE)
    return user


def issue_token_pair(*, user: User) -> dict[str, str]:
    """Return a new JWT access/refresh token pair for ``user``."""
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


def blacklist_refresh_token(*, refresh_token: str) -> None:
    """
    Invalidate a refresh token when blacklist support is enabled.

    The token is always validated; invalid tokens raise ``AuthenticationRequiredError``
    even when blacklisting is disabled. When ``BLACKLIST_AFTER_ROTATION`` is off,
    valid tokens are accepted without server-side invalidation.
    """
    try:
        token = RefreshToken(refresh_token)
    except TokenError as exc:
        raise AuthenticationRequiredError(message="Token is invalid or expired.") from exc

    if settings.SIMPLE_JWT.get("BLACKLIST_AFTER_ROTATION", False):
        token.blacklist()
