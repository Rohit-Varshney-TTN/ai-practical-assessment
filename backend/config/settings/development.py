"""Development settings — local debugging and verbose logging."""
from __future__ import annotations

from config.env import env_bool, env_list
from config.jwt import jwt_authentication_classes, session_authentication_class

from .base import *  # noqa: F403

DEBUG = env_bool("DEBUG", default=True)

ALLOWED_HOSTS = env_list(
    "ALLOWED_HOSTS",
    default=["localhost", "127.0.0.1", "backend", "0.0.0.0"],
)

# Production must never use this setting.
CORS_ALLOW_ALL_ORIGINS = False

# JWT is primary; session auth supports the browsable API and CSRF flows in dev.
REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"] = [  # noqa: F405
    *jwt_authentication_classes(),
    session_authentication_class(),
]

REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = [  # noqa: F405
    "rest_framework.renderers.JSONRenderer",
    "rest_framework.renderers.BrowsableAPIRenderer",
]

LOGGING["formatters"]["simple"]["format"] = (  # noqa: F405
    "level=%(levelname)s time=%(asctime)s logger=%(name)s message=%(message)s"
)
