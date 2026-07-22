"""Django admin registrations for the comments app."""

from django.contrib import admin

from apps.comments.models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin configuration for ticket comments."""

    list_display = ("ticket", "message_preview", "created_by", "created_at")
    list_filter = ("created_at", "created_by", "ticket")
    search_fields = ("message", "ticket__title", "created_by__email")
    ordering = ("-created_at",)
    readonly_fields = ("id", "created_at")
    autocomplete_fields = ("ticket", "created_by")

    fieldsets = (
        (None, {"fields": ("ticket", "message", "created_by")}),
        ("Audit", {"fields": ("id", "created_at")}),
    )

    @admin.display(description="Message")
    def message_preview(self, obj: Comment) -> str:
        if len(obj.message) <= 80:
            return obj.message
        return f"{obj.message[:80]}..."
