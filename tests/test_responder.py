"""Tests for SupportResponder."""
from __future__ import annotations
import pytest
from src.services.responder import SupportResponder


# ---------------------------------------------------------------------------
# High-confidence AI path
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_good_context_returns_confident_response(mock_ai_good, sample_search_results):
    """Good context + good AI → high confidence, no escalation."""
    responder = SupportResponder(mock_ai_good, confidence_threshold=0.7)
    resp = await responder.generate_response("What's the Pro plan?", sample_search_results)
    assert resp.confidence >= 0.7
    assert not resp.should_escalate
    assert "Pro plan" in resp.answer or len(resp.answer) > 5


# ---------------------------------------------------------------------------
# Low-confidence path → escalation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_low_confidence_triggers_escalation(mock_ai_low_confidence, sample_search_results):
    """AI confidence < threshold → escalate."""
    responder = SupportResponder(mock_ai_low_confidence, confidence_threshold=0.7)
    resp = await responder.generate_response("Some question", sample_search_results)
    assert resp.should_escalate
    assert resp.escalation_reason is not None


# ---------------------------------------------------------------------------
# Escalation keywords
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_escalation_keyword_forces_escalation(mock_ai_good, sample_search_results):
    """Query with 'manager' keyword → escalated regardless of confidence."""
    responder = SupportResponder(mock_ai_good, confidence_threshold=0.7)
    resp = await responder.generate_response(
        "I want to speak to a manager", sample_search_results
    )
    assert resp.should_escalate
    assert "human" in resp.escalation_reason.lower() or "manager" in resp.escalation_reason.lower()


# ---------------------------------------------------------------------------
# No search results → escalation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_no_results_triggers_escalation(mock_ai_good):
    """Empty context → top_score=0 → escalated."""
    responder = SupportResponder(mock_ai_good, confidence_threshold=0.7)
    resp = await responder.generate_response("Random question", context_chunks=[])
    assert resp.should_escalate


# ---------------------------------------------------------------------------
# Template fallback when AI unavailable
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_template_fallback_when_ai_unavailable(mock_ai_none, sample_search_results):
    """No AI → template fallback with confidence 0.3 and escalation."""
    responder = SupportResponder(mock_ai_none, confidence_threshold=0.7)
    resp = await responder.generate_response("What plan should I pick?", sample_search_results)
    assert resp.confidence == pytest.approx(0.3)
    assert resp.should_escalate
    assert len(resp.answer) > 0


# ---------------------------------------------------------------------------
# Template fallback with empty results
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_template_fallback_empty_results(mock_ai_none):
    """No AI, no results → generic cannot-help message."""
    responder = SupportResponder(mock_ai_none, confidence_threshold=0.7)
    resp = await responder.generate_response("anything", context_chunks=[])
    assert "contact" in resp.answer.lower() or "support" in resp.answer.lower()
    assert resp.should_escalate
