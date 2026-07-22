from __future__ import annotations

from rest_framework import serializers

from apps.core.constants import API_DATETIME_FORMAT
from apps.core.utils.datetime import to_api_datetime


class APIDateTimeField(serializers.DateTimeField):
    """Serialize datetimes in the API contract UTC format."""

    format = API_DATETIME_FORMAT
    default_timezone = None

    def to_representation(self, value):
        if value is None:
            return None
        return to_api_datetime(value)
