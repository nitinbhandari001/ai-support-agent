"""AI response generation with citations and confidence-based escalation."""
from __future__ import annotations
import json
import re
from typing import Optional
import structlog
from src.models import CustomerContext, SearchResult, SupportResponse
from src.services.ai import AIService

log = structlog.get_logger(__name__)

_ESCALATION_KEYWORDS = re.compile(
    r"\b(speak to (a )?human|manager|supervisor|lawsuit|refund|cancel|escalate|legal|fraud)\b",
    re.IGNORECASE,
)

_SYSTEM_PROMPT = """\
You are a helpful customer support agent for FlowSync, a workflow automation platform.
Answer ONLY based on the provided knowledge base articles. Do not invent information.
If you cannot confidently answer from the provided context, say so honestly.

Respond with valid JSON only:
{
  "answer": "<your response to the customer>",
  "confidence": <float 0.0-1.0>,
  "sources": ["<article title 1>", "<article title 2>"],
  "suggested_actions": ["<action 1>", "<action 2>"]
}

Confidence guide: 0.9+ = article directly answers; 0.7-0.9 = article partially answers;
0.5-0.7 = related but incomplete; <0.5 = no relevant info found."""


class SupportResponder:
    def __init__(self, ai: AIService, confidence_threshold: float = 0.7) -> None:
        self._ai = ai
        self._threshold = confidence_threshold

    async def generate_response(
        self,
        query: str,
        context_chunks: list[SearchResult],
        customer: Optional[CustomerContext] = None,
    ) -> SupportResponse:
        """Generate AI response with citations and escalation decision."""
        # Build user prompt
        kb_section = "\n\n".join(
            f"[{r.title} | {r.category} | score={r.score:.2f}]\n{r.content}"
            for r in context_chunks
        )
        customer_section = ""
        if customer:
            customer_section = (
                f"\nCustomer context:\n"
                f"- Name: {customer.name}, Plan: {customer.plan}\n"
                f"- Account age: {customer.account_age_days} days, Open tickets: {customer.open_tickets}\n"
            )

        user_prompt = (
            f"Customer question: {query}\n{customer_section}\n"
            f"Knowledge base articles:\n{kb_section or 'No relevant articles found.'}"
        )

        raw = self._ai.call_llm(_SYSTEM_PROMPT, user_prompt)
        if raw:
            try:
                cleaned = raw.strip()
                if cleaned.startswith("```"):
                    cleaned = re.sub(r"^```[a-z]*\n?", "", cleaned)
                    cleaned = re.sub(r"\n?```$", "", cleaned)
                data = json.loads(cleaned)
                confidence = float(data.get("confidence", 0.5))
                should_escalate, reason = self._check_escalation(
                    query, confidence, context_chunks
                )
                return SupportResponse(
                    answer=str(data.get("answer", "")),
                    confidence=confidence,
                    sources=data.get("sources", []),
                    suggested_actions=data.get("suggested_actions", []),
                    should_escalate=should_escalate,
                    escalation_reason=reason,
                )
            except Exception as exc:
                log.warning("response_parse_failed", error=str(exc))

        # Template fallback
        return self._template_fallback(query, context_chunks)

    def _check_escalation(
        self, query: str, confidence: float, chunks: list[SearchResult]
    ) -> tuple[bool, Optional[str]]:
        if _ESCALATION_KEYWORDS.search(query):
            return True, "Customer requested human assistance"
        if confidence < self._threshold:
            return True, f"Low AI confidence ({confidence:.0%})"
        top_score = max((c.score for c in chunks), default=0.0)
        if top_score < 0.5:
            return True, "No sufficiently relevant KB articles found"
        return False, None

    def _template_fallback(self, query: str, chunks: list[SearchResult]) -> SupportResponse:
        titles = [r.title for r in chunks[:3]]
        if titles:
            answer = (
                "I found these related articles that may help:\n"
                + "\n".join(f"- {t}" for t in titles)
                + "\n\nFor a detailed answer, please contact our support team."
            )
        else:
            answer = "I couldn't find relevant information. Please contact our support team."
        return SupportResponse(
            answer=answer,
            confidence=0.3,
            sources=[r.title for r in chunks[:3]],
            should_escalate=True,
            escalation_reason="AI service unavailable, template response used",
        )
