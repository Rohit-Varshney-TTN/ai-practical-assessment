# Generated manually for conversation memory models

import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="AssistantConversation",
            fields=[
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ("title", models.CharField(blank=True, default="", max_length=200)),
                (
                    "status",
                    models.CharField(
                        choices=[("active", "Active"), ("archived", "Archived")],
                        db_index=True,
                        default="active",
                        max_length=20,
                    ),
                ),
                (
                    "referenced_ticket_ids",
                    models.JSONField(
                        blank=True,
                        default=list,
                        help_text="Ticket UUID strings mentioned during this conversation.",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        db_column="user_id",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="assistant_conversations",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "db_table": "assistant_conversations",
                "ordering": ["-updated_at"],
            },
        ),
        migrations.CreateModel(
            name="AssistantMessage",
            fields=[
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                (
                    "role",
                    models.CharField(
                        choices=[
                            ("user", "User"),
                            ("assistant", "Assistant"),
                            ("system", "System"),
                        ],
                        max_length=20,
                    ),
                ),
                ("content", models.TextField(max_length=16000)),
                ("sequence", models.PositiveIntegerField()),
                (
                    "referenced_ticket_ids",
                    models.JSONField(
                        blank=True,
                        default=list,
                        help_text="Ticket UUID strings referenced in this message.",
                    ),
                ),
                (
                    "conversation",
                    models.ForeignKey(
                        db_column="conversation_id",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="messages",
                        to="ai_assistant.assistantconversation",
                    ),
                ),
            ],
            options={
                "db_table": "assistant_messages",
                "ordering": ["sequence"],
            },
        ),
        migrations.CreateModel(
            name="AssistantConversationSummary",
            fields=[
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ("body", models.TextField(max_length=12000)),
                (
                    "structured",
                    models.JSONField(
                        blank=True,
                        default=dict,
                        help_text="Machine-readable fields: ticket_ids, pending_actions, open_questions, etc.",
                    ),
                ),
                ("summarizes_through_sequence", models.PositiveIntegerField()),
                (
                    "conversation",
                    models.OneToOneField(
                        db_column="conversation_id",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="summary",
                        to="ai_assistant.assistantconversation",
                    ),
                ),
            ],
            options={
                "db_table": "assistant_conversation_summaries",
            },
        ),
        migrations.AddIndex(
            model_name="assistantconversation",
            index=models.Index(fields=["user", "-updated_at"], name="idx_asst_conv_user_upd"),
        ),
        migrations.AddIndex(
            model_name="assistantconversation",
            index=models.Index(fields=["status"], name="idx_asst_conv_status"),
        ),
        migrations.AddIndex(
            model_name="assistantmessage",
            index=models.Index(fields=["conversation", "sequence"], name="idx_asst_msg_conv_seq"),
        ),
        migrations.AddConstraint(
            model_name="assistantmessage",
            constraint=models.UniqueConstraint(
                fields=("conversation", "sequence"),
                name="uq_asst_msg_conv_sequence",
            ),
        ),
    ]