"""Root URL configuration for the Support Ticket Management System."""
from __future__ import annotations

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from apps.core.api.csrf import CSRFTokenView
from apps.core.api.health import LivenessView, ReadinessView

urlpatterns = [
    path("admin/", admin.site.urls),
    # Health probes (unauthenticated) used by Docker/orchestrator health checks.
    path("api/v1/health/", LivenessView.as_view(), name="health-liveness"),
    path("api/v1/health/ready/", ReadinessView.as_view(), name="health-readiness"),
    path("api/v1/auth/csrf/", CSRFTokenView.as_view(), name="auth-csrf"),
    # OpenAPI schema and documentation
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/v1/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/v1/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
    path("api-auth/", include("rest_framework.urls")),
    path("api/v1/", include("apps.tickets.api.urls")),
    path("api/v1/", include("apps.users.api.urls")),
    path("api/v1/", include("apps.ai_assistant.api.urls")),
]
