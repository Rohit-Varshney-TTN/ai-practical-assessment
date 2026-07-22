"""API URL routes for the users app."""

from django.urls import URLPattern, URLResolver, path

from apps.users.api.views import UserListView

urlpatterns: list[URLPattern | URLResolver] = [
    path("users/", UserListView.as_view(), name="user-list"),
]
