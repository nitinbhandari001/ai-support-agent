"""Anthropic Claude helpers for support agent."""
from typing import Any
import anthropic
from ..config import Config


class AIClient:
    """Wrapper around Anthropic API."""

    def __init__(self, config: Config) -> None:
        self.client = anthropic.Anthropic(api_key=config.anthropic_api_key)

    def answer_question(self, question: str, context_chunks: list[str]) -> str:
        """Generate answer from KB context. Returns answer string."""
        raise NotImplementedError("TODO")

    def classify_intent(self, message: str) -> dict[str, Any]:
        """Classify message intent. Returns intent/confidence/entities dict."""
        raise NotImplementedError("TODO")
