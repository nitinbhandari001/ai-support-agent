"""Seed in-memory ticket store with fake data (for demo / testing)."""
from __future__ import annotations
import asyncio
import random
import uuid
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

SUBJECTS = [
    "Can't log in after password reset",
    "Workflow not triggering on webhook",
    "Billing invoice shows wrong amount",
    "How do I cancel my subscription?",
    "API rate limit hit unexpectedly",
    "Google Sheets sync stopped working",
    "Need help setting up 2FA",
    "Slack integration not sending messages",
    "Want to export all my workflow data",
    "Upgrade from Starter to Pro",
    "Error ERR-1002 on every run",
    "How to add team members?",
    "Zapier integration failing",
    "Run history not loading",
    "Performance is very slow today",
    "Need refund for accidental renewal",
    "Can't find my invoice",
    "Webhook signature verification failing",
    "How do I use the API?",
    "Account locked after too many attempts",
]

CUSTOMERS = ["cust_001", "cust_002", "cust_003", "cust_004"]
STATUSES = ["open", "in_progress", "resolved", "escalated", "closed"]
PRIORITIES = ["low", "medium", "high", "urgent"]
CATEGORIES = ["billing", "account", "integrations", "troubleshooting", "product"]


async def seed(count: int) -> None:
    from src.config import get_settings
    from src.services.ticket_store import TicketStore
    from src.models import Ticket, TicketStatus, TicketPriority

    store = TicketStore()
    for i in range(count):
        subject = random.choice(SUBJECTS)
        days_ago = random.randint(0, 30)
        created = datetime.utcnow() - timedelta(days=days_ago)
        status = random.choice(STATUSES)
        ticket = Ticket(
            id=f"TKT-{uuid.uuid4().hex[:6].upper()}",
            customer_id=random.choice(CUSTOMERS),
            subject=subject,
            description=f"Customer reported: {subject}. Additional context provided via email.",
            status=TicketStatus(status),
            priority=TicketPriority(random.choice(PRIORITIES)),
            category=random.choice(CATEGORIES),
            ai_confidence=random.uniform(0.4, 0.95),
            ai_sources=random.sample(CATEGORIES, k=random.randint(1, 3)),
            created_at=created,
            updated_at=created + timedelta(hours=random.randint(0, 24)),
        )
        await store.create(ticket)
        print(f"  {ticket.id}: {ticket.subject} [{ticket.status.value}]")
    print(f"\nSeeded {count} tickets.")


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Seed fake support tickets")
    parser.add_argument("--count", type=int, default=15)
    args = parser.parse_args()
    asyncio.run(seed(args.count))


if __name__ == "__main__":
    main()
