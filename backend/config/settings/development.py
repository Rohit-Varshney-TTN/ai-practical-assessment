"""Development settings — local debugging and verbose logging."""
from __future__ import annotations

from .base import *  # noqa: F403

DEBUG = True

ALLOWED_HOSTS = ["*"]

# Development: allow all origins when CORS_ALLOWED_ORIGINS is not restrictive enough locally.
# Production must never use this setting.
CORS_ALLOW_ALL_ORIGINS = False

REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = [  # noqa: F405
    "rest_framework.renderers.JSONRenderer",
    "rest_framework.renderers.BrowsableAPIRenderer",
]

LOGGING["formatters"]["simple"]["format"] = (  # noqa: F405
    "{levelname} {asctime} {name} {message}"
)
