"""API URL routes for the users app."""

from django.urls import URLPattern, URLResolver, path

from apps.users.api.views import (
    CurrentUserProfileView,
    LoginView,
    LogoutView,
    TokenRefreshView,
    UserListView,
)

urlpatterns: list[URLPattern | URLResolver] = [
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", CurrentUserProfileView.as_view(), name="auth-me"),
    path("users/", UserListView.as_view(), name="user-list"),
]
