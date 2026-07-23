"""
JWT configuration for ``djangorestframework-simplejwt``.

Token lifetimes and rotation flags are read from environment variables (see
``.env.example``). Defaults align with ``api-contract.md`` (15-minute access,
7-day refresh) and project security rules.
"""

from __future__ import annotations

from datetime import timedelta

from config.env import env, env_bool, env_int


def simple_jwt_settings(*, signing_key: str) -> dict[str, object]:
    """
    Build the ``SIMPLE_JWT`` settings dict.

    ``signing_key`` is typically Django's ``SECRET_KEY``. Override with
    ``JWT_SIGNING_KEY`` in production to separate token signing from session
    signing.
    """
    rotate_refresh_tokens = env_bool("JWT_ROTATE_REFRESH_TOKENS", default=True)
    blacklist_after_rotation = env_bool("JWT_BLACKLIST_AFTER_ROTATION", default=True)

    return {
        "ACCESS_TOKEN_LIFETIME": timedelta(
            minutes=env_int("JWT_ACCESS_TOKEN_LIFETIME_MINUTES", 15),
        ),
        "REFRESH_TOKEN_LIFETIME": timedelta(
            days=env_int("JWT_REFRESH_TOKEN_LIFETIME_DAYS", 7),
        ),
        "ROTATE_REFRESH_TOKENS": rotate_refresh_tokens,
        "BLACKLIST_AFTER_ROTATION": blacklist_after_rotation,
        "UPDATE_LAST_LOGIN": False,
        "ALGORITHM": env("JWT_ALGORITHM", "HS256"),
        "SIGNING_KEY": env("JWT_SIGNING_KEY", signing_key),
        "AUTH_HEADER_TYPES": ("Bearer",),
        "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
        "USER_ID_FIELD": "id",
        "USER_ID_CLAIM": "user_id",
        "TOKEN_TYPE_CLAIM": "token_type",
        "JTI_CLAIM": "jti",
    }


def jwt_authentication_classes() -> list[str]:
    """Primary API authentication: JWT bearer tokens."""
    return [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ]


def session_authentication_class() -> str:
    """Secondary authentication for browsable API and CSRF-protected session flows."""
    return "rest_framework.authentication.SessionAuthentication"
