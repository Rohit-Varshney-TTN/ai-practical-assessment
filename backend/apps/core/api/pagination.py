from __future__ import annotations

from rest_framework.pagination import PageNumberPagination

from apps.core.constants import (
    DEFAULT_PAGE_SIZE,
    MAX_PAGE_SIZE,
    PAGE_SIZE_QUERY_PARAM,
)


class StandardPagination(PageNumberPagination):
    """Project-wide page-number pagination (DD-10, API contract)."""

    page_size = DEFAULT_PAGE_SIZE
    page_size_query_param = PAGE_SIZE_QUERY_PARAM
    max_page_size = MAX_PAGE_SIZE
