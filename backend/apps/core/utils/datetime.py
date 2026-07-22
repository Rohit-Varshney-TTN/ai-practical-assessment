from __future__ import annotations

from datetime import datetime

from django.utils import timezone as django_tz

from apps.core.constants import API_DATETIME_FORMAT


def to_api_datetime(value: datetime) -> str:
    """Serialize a datetime as UTC ISO 8601 with ``Z`` suffix (API contract)."""
    if django_tz.is_naive(value):
        value = django_tz.make_aware(value, django_tz.utc)
    utc_value = django_tz.localtime(value, django_tz.utc)
    return utc_value.strftime(API_DATETIME_FORMAT)
