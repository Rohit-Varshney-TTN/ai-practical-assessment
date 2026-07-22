"""
WSGI config for the Support Ticket Management System.

Exposes the WSGI callable as a module-level variable named ``application``.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

repo_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(repo_root / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
