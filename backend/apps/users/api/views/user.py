"""User REST API views."""

from __future__ import annotations

from rest_framework import generics
from apps.core.permissions import IsAuthenticatedAPIUser

from apps.core.api.pagination import StandardPagination
from apps.users.api.serializers import UserReadSerializer
from apps.users.selectors import list_users


class UserListView(generics.ListAPIView):
    """Read-only paginated list of active users for assignment dropdowns."""

    permission_classes = [IsAuthenticatedAPIUser]
    serializer_class = UserReadSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        return list_users()
