"""MCP tools for support ticket management."""
from typing import Any
from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register ticket tools."""

    @mcp.tool()
    def create_ticket(
        customer_id: str,
        subject: str,
        description: str,
        priority: str = "medium",
    ) -> dict[str, Any]:
        """Create a new support ticket.

        Args:
            customer_id: Customer UUID.
            subject: Ticket subject.
            description: Problem description.
            priority: low/medium/high/urgent.

        Returns:
            Created ticket with id, status, created_at.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def update_ticket(ticket_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        """Update ticket fields.

        Args:
            ticket_id: Ticket UUID.
            updates: Fields to update.

        Returns:
            Updated ticket record.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def resolve_ticket(ticket_id: str, resolution_note: str) -> dict[str, Any]:
        """Mark a ticket as resolved.

        Args:
            ticket_id: Ticket UUID.
            resolution_note: Resolution summary.

        Returns:
            Resolved ticket record.
        """
        raise NotImplementedError("TODO")
