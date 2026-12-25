from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0002_conversation_pending_operation"),
    ]

    operations = [
        migrations.AlterField(
            model_name="assistantconversationsummary",
            name="summarizes_through_sequence",
            field=models.PositiveIntegerField(
                help_text="Inclusive sequence number covered by this summary.",
            ),
        ),
    ]