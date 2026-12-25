from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("ai_assistant", "0001_conversation_memory"),
    ]

    operations = [
        migrations.AddField(
            model_name="assistantconversation",
            name="pending_operation",
            field=models.JSONField(
                blank=True,
                default=None,
                help_text="Awaiting user confirmation before executing a consequential MCP tool.",
                null=True,
            ),
        ),
    ]