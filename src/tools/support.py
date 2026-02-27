"""Main RAG support tool — answer_question and escalate_to_human."""
from __future__ import annotations
import uuid
from datetime import datetime
from typing import Optional
import structlog
from src.models import Ticket, TicketStatus, TicketPriority
from src.tools.customer import _CUSTOMERS, _BY_EMAIL

log = structlog.get_logger(__name__)


def register_support_tools(mcp, container):
    """Register the main support tools on the MCP server."""

    @mcp.tool
    async def answer_question(question: str, customer_id: Optional[str] = None) -> str:
        """Answer a customer support question using the FlowSync knowledge base.

        Retrieves relevant KB articles, generates a response with citations, and
        escalates to a human agent if confidence is low or the question requires it.

        Args:
            question: The customer's support question.
            customer_id: Optional customer ID or email for personalised responses.
        """
        # 1. Retrieve relevant KB chunks
        retrieval = await container.retriever.retrieve(
            question, top_k=container.settings.top_k_results
        )

        # 2. Optionally get customer context
        customer = None
        if customer_id:
            customer = _CUSTOMERS.get(customer_id) or _BY_EMAIL.get(customer_id)

        # 3. Generate AI response
        response = await container.responder.generate_response(
            query=question,
            context_chunks=retrieval.results,
            customer=customer,
        )

        # 4. Handle escalation
        if response.should_escalate:
            ticket = Ticket(
                id=f"TKT-{uuid.uuid4().hex[:6].upper()}",
                customer_id=customer_id or "unknown",
                subject=question[:100],
                description=question,
                status=TicketStatus.escalated,
                priority=TicketPriority.high,
                ai_response=response.answer,
                ai_confidence=response.confidence,
                ai_sources=response.sources,
                escalation_reason=response.escalation_reason,
            )
            await container.tickets.create(ticket)
            await container.slack.notify_escalation(ticket, customer)
            escalation_note = f"\n\nTicket {ticket.id} created and escalated to support team."
        else:
            escalation_note = ""

        # 5. Build formatted response
        sources_text = ""
        if response.sources:
            sources_text = "\n\nSources: " + ", ".join(response.sources)
        confidence_text = f"\nConfidence: {response.confidence:.0%}"
        actions_text = ""
        if response.suggested_actions:
            actions_text = "\nSuggested actions: " + ", ".join(response.suggested_actions)

        return response.answer + sources_text + confidence_text + actions_text + escalation_note

    @mcp.tool
    async def escalate_to_human(ticket_id: str, reason: str) -> str:
        """Manually escalate an existing ticket to a human support agent.

        Sends a Slack notification and updates ticket status to escalated.

        Args:
            ticket_id: Ticket ID to escalate (e.g. TKT-ABC123).
            reason: Reason for escalation.
        """
        ticket = await container.tickets.get(ticket_id)
        if not ticket:
            return f"Ticket '{ticket_id}' not found."

        updated = await container.tickets.update(
            ticket_id,
            status=TicketStatus.escalated,
            escalation_reason=reason,
        )
        customer = _CUSTOMERS.get(updated.customer_id)
        await container.slack.notify_escalation(updated, customer)
        return (
            f"Ticket {ticket_id} escalated.\n"
            f"Reason: {reason}\n"
            f"Slack notification sent to {container.settings.slack_channel_escalations}"
        )
