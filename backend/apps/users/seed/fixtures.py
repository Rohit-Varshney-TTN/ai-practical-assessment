"""Seed fixture definitions for local development (see data-model.md)."""

from __future__ import annotations

from typing import Any, TypedDict

from apps.core.enums import TicketPriority, TicketStatus

DEFAULT_SEED_PASSWORD = "ChangeMe123!"


class SeedUser(TypedDict):
    email: str
    first_name: str
    last_name: str
    is_staff: bool


class SeedTicket(TypedDict, total=False):
    title: str
    description: str
    status: str
    priority: str
    created_by_email: str
    assigned_to_email: str | None


class SeedComment(TypedDict):
    ticket_title: str
    created_by_email: str
    message: str


SEED_USERS: list[SeedUser] = [
    {
        "email": "alice@company.com",
        "first_name": "Alice",
        "last_name": "Johnson",
        "is_staff": False,
    },
    {
        "email": "bob@company.com",
        "first_name": "Bob",
        "last_name": "Smith",
        "is_staff": True,
    },
    {
        "email": "carol@company.com",
        "first_name": "Carol",
        "last_name": "Williams",
        "is_staff": False,
    },
    {
        "email": "dave@company.com",
        "first_name": "Dave",
        "last_name": "Brown",
        "is_staff": False,
    },
]

SEED_TICKETS: list[SeedTicket] = [
    {
        "title": "VPN access not working",
        "description": (
            "Cannot connect to the corporate VPN since this morning. "
            "Error message: authentication failed after MFA prompt."
        ),
        "status": TicketStatus.OPEN,
        "priority": TicketPriority.HIGH,
        "created_by_email": "alice@company.com",
        "assigned_to_email": "bob@company.com",
    },
    {
        "title": "Laptop running slowly",
        "description": (
            "MacBook Pro has been sluggish for the past week. Applications take "
            "30+ seconds to launch and fans run constantly."
        ),
        "status": TicketStatus.IN_PROGRESS,
        "priority": TicketPriority.MEDIUM,
        "created_by_email": "dave@company.com",
        "assigned_to_email": "carol@company.com",
    },
    {
        "title": "Software license renewal",
        "description": (
            "Adobe Creative Cloud license expires at end of month. "
            "Need renewal approval for the design team."
        ),
        "status": TicketStatus.RESOLVED,
        "priority": TicketPriority.LOW,
        "created_by_email": "alice@company.com",
        "assigned_to_email": "bob@company.com",
    },
    {
        "title": "Monitor replacement complete",
        "description": (
            "External monitor flickering issue resolved by replacing the display "
            "cable and docking station."
        ),
        "status": TicketStatus.CLOSED,
        "priority": TicketPriority.LOW,
        "created_by_email": "dave@company.com",
        "assigned_to_email": "carol@company.com",
    },
    {
        "title": "Duplicate ticket — withdrawn",
        "description": (
            "Submitted twice by mistake while VPN was down. "
            "Original ticket already tracked separately."
        ),
        "status": TicketStatus.CANCELLED,
        "priority": TicketPriority.MEDIUM,
        "created_by_email": "alice@company.com",
        "assigned_to_email": None,
    },
    {
        "title": "New hire setup request",
        "description": (
            "New engineer starts Monday. Needs laptop, email account, VPN access, "
            "and access to the staging environment."
        ),
        "status": TicketStatus.OPEN,
        "priority": TicketPriority.CRITICAL,
        "created_by_email": "dave@company.com",
        "assigned_to_email": None,
    },
]

SEED_COMMENTS: list[SeedComment] = [
    {
        "ticket_title": "Laptop running slowly",
        "created_by_email": "bob@company.com",
        "message": (
            "I ran disk cleanup and freed 12 GB of space. Performance improved "
            "temporarily — please monitor for another day."
        ),
    },
    {
        "ticket_title": "Laptop running slowly",
        "created_by_email": "carol@company.com",
        "message": (
            "Please run a full malware scan and share the results. "
            "Also check Activity Monitor for high CPU processes."
        ),
    },
    {
        "ticket_title": "Laptop running slowly",
        "created_by_email": "dave@company.com",
        "message": "Scan completed with no threats found. CPU spikes when Slack starts.",
    },
    {
        "ticket_title": "Monitor replacement complete",
        "created_by_email": "carol@company.com",
        "message": (
            "Closing note: replacement cable installed and verified stable for 48 hours."
        ),
    },
]
