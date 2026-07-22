"""Shared application constants."""

from __future__ import annotations

# API
API_VERSION = "v1"
API_PREFIX = f"/api/{API_VERSION}"

# Pagination (DD-10)
DEFAULT_PAGE_SIZE = 25
MAX_PAGE_SIZE = 100
PAGE_SIZE_QUERY_PARAM = "page_size"

# Field length limits (DD-11)
TITLE_MAX_LENGTH = 200
DESCRIPTION_MAX_LENGTH = 5000
COMMENT_MAX_LENGTH = 2000

# Request correlation
REQUEST_ID_HEADER = "X-Request-ID"

# Datetime serialization (API contract)
API_DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
