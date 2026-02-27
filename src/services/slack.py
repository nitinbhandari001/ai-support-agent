"""Slack escalation notifier with structlog fallback."""
from __future__ import annotations
from typing import Optional
import structlog
from src.models import Ticket, CustomerContext

log = structlog.get_logger(__name__)


class SlackNotifier:
    def __init__(self, token: str, channel: str) -> None:
        self._token = token
        self._channel = channel
        self._client = None
        if token:
            try:
                from slack_sdk import WebClient
                self._client = WebClient(token=token)
            except Exception:
                pass

    async def notify_escalation(
        self, ticket: Ticket, customer: Optional[CustomerContext] = None
    ) -> bool:
        """Send escalation alert. Returns True on success."""
        text = (
            f"*ESCALATION* — Ticket {ticket.id}\n"
            f"*Subject:* {ticket.subject}\n"
            f"*Priority:* {ticket.priority.value} | *Customer:* {customer.name if customer else ticket.customer_id}\n"
            f"*AI Confidence:* {ticket.ai_confidence:.0%}\n"
            f"*Reason:* {ticket.escalation_reason or 'N/A'}\n"
            f"*AI Response:* {(ticket.ai_response or '')[:300]}..."
        )
        if self._client:
            try:
                blocks = [
                    {"type": "section", "text": {"type": "mrkdwn", "text": text}},
                    {"type": "divider"},
                    {
                        "type": "context",
                        "elements": [
                            {"type": "mrkdwn", "text": f"Sources: {', '.join(ticket.ai_sources[:3]) or 'none'}"}
                        ],
                    },
                ]
                self._client.chat_postMessage(channel=self._channel, text=text, blocks=blocks)
                return True
            except Exception as exc:
                log.warning("slack_escalation_failed", error=str(exc))
        log.info("escalation_notification", ticket_id=ticket.id, subject=ticket.subject,
                 priority=ticket.priority.value, channel=self._channel)
        return False
