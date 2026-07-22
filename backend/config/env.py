"""
Environment loading and typed accessors for Django settings.

Loads variables from the repository-root ``.env`` file (see ``.env.example``).
Never hardcode secrets in application code — read them from the environment.
"""
from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_ENV_FILE = REPO_ROOT / ".env"


def load_environment(env_file: Path | None = None) -> Path | None:
    """
    Load environment variables from the project ``.env`` file.

    Returns the path that was loaded, or ``None`` when the file does not exist
    (for example in CI where variables are injected directly).
    """
    path = env_file or DEFAULT_ENV_FILE
    if path.is_file():
        load_dotenv(path, override=False)
        return path
    return None


def env(key: str, default: str | None = None) -> str:
    """Read a string environment variable."""
    value = os.environ.get(key, default)
    if value is None:
        raise ValueError(f"Missing required environment variable: {key}")
    return value


def env_bool(key: str, default: bool = False) -> bool:
    """Parse a boolean environment variable (1, true, yes, on)."""
    raw = os.environ.get(key)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def env_int(key: str, default: int) -> int:
    """Parse an integer environment variable."""
    raw = os.environ.get(key)
    if raw is None:
        return default
    return int(raw)


def env_list(key: str, default: list[str] | None = None) -> list[str]:
    """Parse a comma-separated list from the environment."""
    raw = os.environ.get(key)
    if raw is None:
        return list(default or [])
    return [item.strip() for item in raw.split(",") if item.strip()]


def _database_from_url(database_url: str) -> dict[str, object]:
    parsed = urlparse(database_url)
    if parsed.scheme not in {"postgresql", "postgres"}:
        msg = f"Unsupported DATABASE_URL scheme: {parsed.scheme!r}"
        raise ValueError(msg)

    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": parsed.path.lstrip("/"),
        "USER": parsed.username or "",
        "PASSWORD": parsed.password or "",
        "HOST": parsed.hostname or "localhost",
        "PORT": str(parsed.port or 5432),
    }


def database_settings() -> dict[str, dict[str, object]]:
    """
    Build Django ``DATABASES`` configuration.

    ``DATABASE_URL`` takes precedence when set; otherwise individual
    ``POSTGRES_*`` variables are used.
    """
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        default = _database_from_url(database_url)
    else:
        default = {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env("POSTGRES_DB", "support_tickets"),
            "USER": env("POSTGRES_USER", "support_user"),
            "PASSWORD": env("POSTGRES_PASSWORD", ""),
            "HOST": env("POSTGRES_HOST", "localhost"),
            "PORT": env("POSTGRES_PORT", "5432"),
        }

    default["CONN_MAX_AGE"] = env_int("DB_CONN_MAX_AGE", 60)
    default["OPTIONS"] = {}

    return {"default": default}
