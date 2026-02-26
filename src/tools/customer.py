"""MCP tools for customer lookups."""
from typing import Any
from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register customer tools."""

    @mcp.tool()
    def get_customer(email: str) -> dict[str, Any]:
        """Look up a customer by email.

        Args:
            email: Customer email address.

        Returns:
            Customer record with plan, history, open tickets.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def get_customer_tickets(customer_id: str, status: str | None = None) -> list[dict[str, Any]]:
        """List support tickets for a customer.

        Args:
            customer_id: Customer UUID.
            status: Filter by open/closed/all.

        Returns:
            List of ticket records.
        """
        raise NotImplementedError("TODO")
