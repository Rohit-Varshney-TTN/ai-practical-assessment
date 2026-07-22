"""Read-only comment selectors."""

from apps.comments.selectors.comment import get_comments_for_ticket, get_comments_queryset

__all__ = [
    "get_comments_for_ticket",
    "get_comments_queryset",
]
