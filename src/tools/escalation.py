"""MCP tools for escalating tickets to human agents."""
from typing import Any
from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register escalation tools."""

    @mcp.tool()
    def escalate_ticket(
        ticket_id: str,
        reason: str,
        urgency: str = "normal",
    ) -> dict[str, Any]:
        """Escalate a ticket to human support via Slack.

        Args:
            ticket_id: Ticket UUID.
            reason: Why escalation is needed.
            urgency: normal/high/critical.

        Returns:
            Escalation record with slack_ts, assigned_agent.
        """
        raise NotImplementedError("TODO")
