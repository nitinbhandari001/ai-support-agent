"""In-memory ticket store. Replace with PostgreSQL for production."""
from __future__ import annotations
import asyncio
from datetime import datetime
from typing import Optional
from src.models import Ticket, TicketStatus


class TicketStore:
    def __init__(self) -> None:
        self._store: dict[str, Ticket] = {}
        self._lock = asyncio.Lock()

    async def create(self, ticket: Ticket) -> Ticket:
        async with self._lock:
            self._store[ticket.id] = ticket
            return ticket

    async def get(self, ticket_id: str) -> Optional[Ticket]:
        async with self._lock:
            return self._store.get(ticket_id)

    async def update(self, ticket_id: str, **kwargs) -> Optional[Ticket]:
        async with self._lock:
            ticket = self._store.get(ticket_id)
            if not ticket:
                return None
            data = ticket.model_dump()
            data.update(kwargs)
            data["updated_at"] = datetime.utcnow()
            updated = Ticket(**data)
            self._store[ticket_id] = updated
            return updated

    async def list_all(self, status: Optional[TicketStatus] = None, limit: int = 50) -> list[Ticket]:
        async with self._lock:
            tickets = list(self._store.values())
        if status:
            tickets = [t for t in tickets if t.status == status]
        return sorted(tickets, key=lambda t: t.created_at, reverse=True)[:limit]

    async def search(self, query: str) -> list[Ticket]:
        q = query.lower()
        async with self._lock:
            return [
                t for t in self._store.values()
                if q in t.subject.lower() or q in t.description.lower()
            ]

    async def count(self) -> int:
        async with self._lock:
            return len(self._store)
