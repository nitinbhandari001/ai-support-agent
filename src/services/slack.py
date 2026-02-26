"""Slack notification sender for support escalations."""
from typing import Any
from slack_sdk import WebClient
from ..config import Config


class SlackNotifier:
    """Send support notifications via Slack."""

    def __init__(self, config: Config) -> None:
        self.client = WebClient(token=config.slack_bot_token)
        self.channel = config.slack_channel_support

    def send_escalation(self, ticket: dict[str, Any], reason: str, urgency: str) -> str:
        """Post escalation to support channel. Returns Slack message ts."""
        raise NotImplementedError("TODO")

    def send_message(self, channel: str, text: str, blocks: list | None = None) -> str:
        """Send arbitrary Slack message. Returns message ts."""
        raise NotImplementedError("TODO")
