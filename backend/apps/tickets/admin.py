"""Django admin registrations for the tickets app."""

from django.contrib import admin

from apps.tickets.models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    """Admin configuration for support tickets."""

    list_display = (
        "title",
        "status",
        "priority",
        "assigned_to",
        "created_by",
        "created_at",
        "updated_at",
    )
    list_filter = ("status", "priority", "assigned_to", "created_by", "created_at")
    search_fields = ("title", "description", "created_by__email", "assigned_to__email")
    ordering = ("-created_at",)
    readonly_fields = ("id", "created_at", "updated_at")
    autocomplete_fields = ("assigned_to", "created_by")

    fieldsets = (
        (None, {"fields": ("title", "description")}),
        ("Workflow", {"fields": ("status", "priority")}),
        ("Assignment", {"fields": ("assigned_to", "created_by")}),
        ("Audit", {"fields": ("id", "created_at", "updated_at")}),
    )
