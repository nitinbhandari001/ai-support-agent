"""MCP tools for support ticket management."""
from __future__ import annotations
import uuid
from datetime import datetime
from typing import Optional
import structlog
from src.models import Ticket, TicketStatus, TicketPriority

log = structlog.get_logger(__name__)


def register_ticket_tools(mcp, container):
    """Register ticket management tools on the MCP server."""

    @mcp.tool
    async def create_ticket(
        customer_id: str,
        subject: str,
        description: str,
        priority: str = "medium",
    ) -> str:
        """Create a new support ticket for a customer.

        Args:
            customer_id: Customer ID.
            subject: Brief ticket subject.
            description: Full problem description.
            priority: low, medium, high, or urgent.
        """
        try:
            prio = TicketPriority(priority)
        except ValueError:
            prio = TicketPriority.medium
        ticket = Ticket(
            id=f"TKT-{uuid.uuid4().hex[:6].upper()}",
            customer_id=customer_id,
            subject=subject,
            description=description,
            priority=prio,
        )
        await container.tickets.create(ticket)
        return (
            f"Ticket created: {ticket.id}\n"
            f"Subject: {ticket.subject}\n"
            f"Priority: {ticket.priority.value} | Status: {ticket.status.value}"
        )

    @mcp.tool
    async def update_ticket(
        ticket_id: str,
        status: Optional[str] = None,
        assigned_to: Optional[str] = None,
    ) -> str:
        """Update a support ticket's status or assignment.

        Args:
            ticket_id: Ticket ID (e.g. TKT-ABC123).
            status: New status — open, in_progress, waiting_on_customer, escalated, resolved, closed.
            assigned_to: Agent name or email to assign to.
        """
        kwargs = {}
        if status:
            try:
                kwargs["status"] = TicketStatus(status)
            except ValueError:
                return f"Invalid status '{status}'. Valid: {[s.value for s in TicketStatus]}"
        if assigned_to:
            kwargs["assigned_to"] = assigned_to
        ticket = await container.tickets.update(ticket_id, **kwargs)
        if not ticket:
            return f"Ticket '{ticket_id}' not found."
        return f"Ticket {ticket.id} updated. Status: {ticket.status.value} | Assigned: {ticket.assigned_to or 'unassigned'}"

    @mcp.tool
    async def get_ticket(ticket_id: str) -> str:
        """Get details of a specific support ticket.

        Args:
            ticket_id: Ticket ID (e.g. TKT-ABC123).
        """
        ticket = await container.tickets.get(ticket_id)
        if not ticket:
            return f"Ticket '{ticket_id}' not found."
        return (
            f"Ticket {ticket.id}: {ticket.subject}\n"
            f"Status: {ticket.status.value} | Priority: {ticket.priority.value}\n"
            f"Customer: {ticket.customer_id} | Assigned: {ticket.assigned_to or 'unassigned'}\n"
            f"Created: {ticket.created_at.strftime('%Y-%m-%d %H:%M')}\n"
            f"Description: {ticket.description[:300]}"
        )

    @mcp.tool
    async def list_tickets(status: Optional[str] = None, limit: int = 10) -> str:
        """List support tickets, optionally filtered by status.

        Args:
            status: Filter by status — open, in_progress, escalated, resolved, closed.
            limit: Maximum number of tickets to return (default 10).
        """
        filter_status = None
        if status:
            try:
                filter_status = TicketStatus(status)
            except ValueError:
                return f"Invalid status '{status}'."
        tickets = await container.tickets.list_all(status=filter_status, limit=limit)
        if not tickets:
            return "No tickets found."
        lines = [
            f"- {t.id}: {t.subject} [{t.status.value}] ({t.priority.value})"
            for t in tickets
        ]
        return f"{len(tickets)} ticket(s):\n" + "\n".join(lines)
