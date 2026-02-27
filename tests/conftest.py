"""Shared fixtures for the test suite."""
from __future__ import annotations
import pytest
import pytest_asyncio
from unittest.mock import MagicMock
from src.models import (
    KBArticle, KBChunk, SearchResult, CustomerContext, Ticket,
    TicketStatus, TicketPriority,
)
from src.services.pinecone_store import LocalSearchFallback
from src.services.ai import AIService


# ---------------------------------------------------------------------------
# KB fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_article() -> KBArticle:
    return KBArticle(
        id="billing/pricing-plans",
        title="Pricing Plans",
        category="billing",
        content=(
            "# Pricing Plans\n\n"
            "FlowSync offers three tiers: Free, Pro ($29/mo), and Enterprise.\n\n"
            "The Free plan includes 100 runs/month and basic integrations.\n\n"
            "The Pro plan includes unlimited runs and priority support.\n\n"
            "Enterprise includes custom SLAs and dedicated support."
        ),
    )


@pytest.fixture
def sample_chunks(sample_article) -> list[KBChunk]:
    from src.services.retriever import chunk_article
    return chunk_article(sample_article, chunk_size=200, overlap=50)


@pytest.fixture
def sample_search_results() -> list[SearchResult]:
    return [
        SearchResult(
            chunk_id="billing/pricing-plans#chunk-0",
            article_id="billing/pricing-plans",
            title="Pricing Plans",
            category="billing",
            content="FlowSync offers three tiers: Free, Pro ($29/mo), and Enterprise.",
            score=0.91,
        ),
        SearchResult(
            chunk_id="account/getting-started#chunk-0",
            article_id="account/getting-started",
            title="Getting Started",
            category="account",
            content="Welcome to FlowSync. Set up your first workflow in minutes.",
            score=0.65,
        ),
    ]


# ---------------------------------------------------------------------------
# Customer fixture
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_customer() -> CustomerContext:
    return CustomerContext(
        customer_id="cust_001",
        name="Alice",
        email="alice@acme.com",
        plan="pro",
        account_age_days=180,
        open_tickets=1,
        recent_issues=["webhook delay"],
    )


# ---------------------------------------------------------------------------
# Ticket fixture
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_ticket() -> Ticket:
    return Ticket(
        id="TKT-AABBCC",
        customer_id="cust_001",
        subject="Test ticket",
        description="A test description",
        status=TicketStatus.open,
        priority=TicketPriority.medium,
    )


# ---------------------------------------------------------------------------
# Mock AI
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_ai_none() -> AIService:
    """AI that always returns None (no providers available)."""
    ai = MagicMock(spec=AIService)
    ai.call_llm = MagicMock(return_value=None)
    ai._providers = []
    return ai


@pytest.fixture
def mock_ai_good() -> AIService:
    """AI that returns a plausible JSON response."""
    ai = MagicMock(spec=AIService)
    ai.call_llm = MagicMock(return_value=(
        '{"answer": "Pro plan is $29/month.", '
        '"confidence": 0.92, '
        '"sources": ["Pricing Plans"], '
        '"suggested_actions": ["Upgrade from dashboard"]}'
    ))
    ai._providers = [object()]
    return ai


@pytest.fixture
def mock_ai_low_confidence() -> AIService:
    """AI that returns a low-confidence response."""
    ai = MagicMock(spec=AIService)
    ai.call_llm = MagicMock(return_value=(
        '{"answer": "I am not sure.", '
        '"confidence": 0.4, '
        '"sources": [], '
        '"suggested_actions": []}'
    ))
    ai._providers = [object()]
    return ai


# ---------------------------------------------------------------------------
# Local TF-IDF store fixture
# ---------------------------------------------------------------------------

@pytest.fixture
def local_store() -> LocalSearchFallback:
    return LocalSearchFallback()


# ---------------------------------------------------------------------------
# Async FastAPI test client
# ---------------------------------------------------------------------------

@pytest_asyncio.fixture
async def async_client():
    from httpx import AsyncClient, ASGITransport
    from src.api.app import create_app

    app = create_app()
    async with app.router.lifespan_context(app):
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            yield client
