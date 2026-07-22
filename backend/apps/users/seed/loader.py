"""Idempotent database seed loaders."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from apps.comments.models import Comment
from apps.tickets.models import Ticket
from apps.users.models import User
from apps.users.seed.fixtures import SEED_COMMENTS, SEED_TICKETS, SEED_USERS


@dataclass
class SeedResult:
    users_created: int = 0
    users_updated: int = 0
    tickets_created: int = 0
    tickets_updated: int = 0
    comments_created: int = 0

    @property
    def total_users(self) -> int:
        return len(SEED_USERS)

    @property
    def total_tickets(self) -> int:
        return len(SEED_TICKETS)

    @property
    def total_comments(self) -> int:
        return len(SEED_COMMENTS)


def seed_users(*, password: str, stdout: Any | None = None) -> tuple[dict[str, User], SeedResult]:
    """Create or update seed users keyed by email."""
    result = SeedResult()
    users_by_email: dict[str, User] = {}

    for user_data in SEED_USERS:
        email = user_data["email"]
        defaults = {
            "first_name": user_data["first_name"],
            "last_name": user_data["last_name"],
            "is_active": True,
            "is_staff": user_data["is_staff"],
        }

        user, created = User.objects.get_or_create(email=email, defaults=defaults)
        users_by_email[email] = user

        if created:
            user.set_password(password)
            user.save(update_fields=["password"])
            result.users_created += 1
            if stdout:
                stdout(f"Created user {email}")
            continue

        changed_fields: list[str] = []
        for field_name, value in defaults.items():
            if getattr(user, field_name) != value:
                setattr(user, field_name, value)
                changed_fields.append(field_name)

        if changed_fields:
            user.save(update_fields=changed_fields)
            result.users_updated += 1
            if stdout:
                stdout(f"Updated user {email}: {', '.join(changed_fields)}")

    return users_by_email, result


def seed_tickets(
    *,
    users_by_email: dict[str, User],
    stdout: Any | None = None,
    result: SeedResult | None = None,
) -> dict[str, Ticket]:
    """Create or update seed tickets keyed by title."""
    seed_result = result or SeedResult()
    tickets_by_title: dict[str, Ticket] = {}

    for ticket_data in SEED_TICKETS:
        title = ticket_data["title"]
        created_by = users_by_email[ticket_data["created_by_email"]]
        assigned_email = ticket_data.get("assigned_to_email")
        assigned_to = users_by_email[assigned_email] if assigned_email else None

        defaults = {
            "description": ticket_data["description"],
            "status": ticket_data["status"],
            "priority": ticket_data["priority"],
            "created_by": created_by,
            "assigned_to": assigned_to,
        }

        ticket, created = Ticket.objects.get_or_create(title=title, defaults=defaults)
        tickets_by_title[title] = ticket

        if created:
            seed_result.tickets_created += 1
            if stdout:
                stdout(f"Created ticket {title!r}")
            continue

        changed_fields: list[str] = []
        for field_name, value in defaults.items():
            if getattr(ticket, field_name) != value:
                setattr(ticket, field_name, value)
                changed_fields.append(field_name)

        if changed_fields:
            ticket.save(update_fields=changed_fields)
            seed_result.tickets_updated += 1
            if stdout:
                stdout(f"Updated ticket {title!r}: {', '.join(changed_fields)}")

    return tickets_by_title


def seed_comments(
    *,
    users_by_email: dict[str, User],
    tickets_by_title: dict[str, Ticket],
    stdout: Any | None = None,
    result: SeedResult | None = None,
) -> SeedResult:
    """Create seed comments keyed by ticket, author, and message."""
    seed_result = result or SeedResult()

    for comment_data in SEED_COMMENTS:
        ticket = tickets_by_title[comment_data["ticket_title"]]
        author = users_by_email[comment_data["created_by_email"]]
        message = comment_data["message"]

        _comment, created = Comment.objects.get_or_create(
            ticket=ticket,
            created_by=author,
            message=message,
        )

        if created:
            seed_result.comments_created += 1
            if stdout:
                stdout(f"Created comment on {ticket.title!r} by {author.email}")

    return seed_result


def run_seed(*, password: str, stdout: Any | None = None) -> SeedResult:
    """Run the full idempotent seed workflow."""
    users_by_email, result = seed_users(password=password, stdout=stdout)
    tickets_by_title = seed_tickets(users_by_email=users_by_email, stdout=stdout, result=result)
    seed_comments(users_by_email=users_by_email, tickets_by_title=tickets_by_title, stdout=stdout, result=result)
    return result
