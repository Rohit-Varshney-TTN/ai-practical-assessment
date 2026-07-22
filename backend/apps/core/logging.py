"""Logging configuration helpers for Django."""

from __future__ import annotations

from typing import Any


def build_logging_config(*, log_level: str = "INFO") -> dict[str, Any]:
    """
    Return the project ``LOGGING`` dictionary.

    Uses structured key=value fields in the simple formatter for grep-friendly
    local development. Production can switch to JSON via environment overrides.
    """
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "verbose": {
                "format": (
                    "level=%(levelname)s time=%(asctime)s logger=%(name)s "
                    "module=%(module)s process=%(process)d thread=%(thread)d "
                    "message=%(message)s"
                ),
            },
            "simple": {
                "format": "level=%(levelname)s time=%(asctime)s logger=%(name)s message=%(message)s",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "simple",
            },
        },
        "root": {
            "handlers": ["console"],
            "level": log_level,
        },
        "loggers": {
            "django": {
                "handlers": ["console"],
                "level": log_level,
                "propagate": False,
            },
            "django.request": {
                "handlers": ["console"],
                "level": "WARNING",
                "propagate": False,
            },
            "django.db.backends": {
                "handlers": ["console"],
                "level": "WARNING",
                "propagate": False,
            },
            "apps": {
                "handlers": ["console"],
                "level": log_level,
                "propagate": False,
            },
        },
    }
