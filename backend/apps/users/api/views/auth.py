"""Authentication REST API views."""

from __future__ import annotations

from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema
from apps.core.permissions import AllowUnauthenticatedAccess, IsAuthenticatedAPIUser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.api.responses import no_content_response, success_response
from apps.core.exceptions import ErrorCode
from apps.users.api.serializers import LoginSerializer, LogoutSerializer, TokenRefreshSerializer
from apps.users.api.serializers.user import UserReadSerializer
from apps.users.services import blacklist_refresh_token


class LoginView(APIView):
    """
    Authenticate with email and password.

    Returns a JWT access/refresh token pair and the authenticated user's profile
  summary. Only active pre-seeded users may log in (BR-01).
    """

    authentication_classes: list = []
    permission_classes = [AllowUnauthenticatedAccess]

    @extend_schema(
        tags=["Authentication"],
        summary="Login",
        description=(
            "Authenticate a pre-seeded user with email and password. "
            "Returns JWT access and refresh tokens plus basic user information."
        ),
        request=LoginSerializer,
        responses={
            200: OpenApiResponse(
                description="Authentication successful.",
                response={
                    "type": "object",
                    "properties": {
                        "access": {"type": "string"},
                        "refresh": {"type": "string"},
                        "user": {"$ref": "#/components/schemas/UserRead"},
                    },
                },
                examples=[
                    OpenApiExample(
                        "Success",
                        value={
                            "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                            "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                            "user": {
                                "id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
                                "email": "alice@company.com",
                                "first_name": "Alice",
                                "last_name": "Johnson",
                            },
                        },
                    ),
                ],
            ),
            400: OpenApiResponse(description="Validation error (`VALIDATION_ERROR`)."),
            401: OpenApiResponse(description="Invalid credentials (`AUTHENTICATION_FAILED`)."),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        tokens = serializer.create_tokens()
        return success_response(
            {
                **tokens,
                "user": UserReadSerializer(user).data,
            }
        )


class TokenRefreshView(APIView):
    """
    Obtain a new access token using a valid refresh token.

    When refresh-token rotation is enabled, a new refresh token may also be
    returned.
    """

    authentication_classes: list = []
    permission_classes = [AllowUnauthenticatedAccess]

    @extend_schema(
        tags=["Authentication"],
        summary="Refresh access token",
        description="Exchange a valid refresh token for a new JWT access token.",
        request=TokenRefreshSerializer,
        responses={
            200: OpenApiResponse(
                description="New access token issued.",
                response={
                    "type": "object",
                    "properties": {
                        "access": {"type": "string"},
                        "refresh": {"type": "string"},
                    },
                },
                examples=[
                    OpenApiExample(
                        "Success",
                        value={"access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."},
                    ),
                ],
            ),
            400: OpenApiResponse(description="Validation error (`VALIDATION_ERROR`)."),
            401: OpenApiResponse(
                description="Invalid or expired refresh token (`AUTHENTICATION_REQUIRED`)."
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = TokenRefreshSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return success_response(serializer.validated_data)


class LogoutView(APIView):
    """
    Log out by invalidating the submitted refresh token.

    When JWT blacklist support is enabled, the refresh token is added to the
    blacklist and cannot be reused. When blacklist is disabled, the endpoint
    succeeds without server-side invalidation (the client should discard tokens).
    """

    authentication_classes: list = []
    permission_classes = [AllowUnauthenticatedAccess]

    @extend_schema(
        tags=["Authentication"],
        summary="Logout",
        description=(
            "Invalidate the submitted refresh token when blacklist support is "
            "enabled. Safe to call without an access token."
        ),
        request=LogoutSerializer,
        responses={
            204: OpenApiResponse(description="Logout successful."),
            400: OpenApiResponse(description="Validation error (`VALIDATION_ERROR`)."),
            401: OpenApiResponse(
                description="Invalid or expired refresh token (`AUTHENTICATION_REQUIRED`)."
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        blacklist_refresh_token(refresh_token=serializer.validated_data["refresh"])
        return no_content_response()


class CurrentUserProfileView(APIView):
    """Return the authenticated user's profile summary."""

    permission_classes = [IsAuthenticatedAPIUser]

    @extend_schema(
        tags=["Authentication"],
        summary="Current user profile",
        description="Return the profile of the currently authenticated user.",
        responses={
            200: UserReadSerializer,
            401: OpenApiResponse(
                description=f"Missing or invalid token (`{ErrorCode.AUTHENTICATION_REQUIRED}`)."
            ),
        },
    )
    def get(self, request: Request) -> Response:
        return success_response(UserReadSerializer(request.user).data)
