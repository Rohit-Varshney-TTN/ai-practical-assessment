"""Test settings — fast, isolated runs for the test suite."""
from __future__ import annotations

from config.jwt import jwt_authentication_classes, session_authentication_class

from .base import *  # noqa: F403

DEBUG = False

SECRET_KEY = "test-secret-key-not-for-production"

DATABASES = {  # noqa: F405
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

# Match dev: JWT primary, session secondary (CSRF integration tests need session).
REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"] = [  # noqa: F405
    *jwt_authentication_classes(),
    session_authentication_class(),
]
REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = []  # noqa: F405
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {}  # noqa: F405

# Disable refresh-token blacklist in tests — avoids extra DB tables in SQLite.
SIMPLE_JWT["BLACKLIST_AFTER_ROTATION"] = False  # noqa: F405
SIMPLE_JWT["ROTATE_REFRESH_TOKENS"] = False  # noqa: F405

LOGGING["root"]["level"] = "WARNING"  # noqa: F405
