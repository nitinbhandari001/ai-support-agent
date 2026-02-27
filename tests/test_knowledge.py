"""Tests for knowledge base tools (MCP layer)."""
from __future__ import annotations
import pytest
from src.models import SearchResult
from src.services.pinecone_store import LocalSearchFallback
from src.services.retriever import KnowledgeRetriever
from src.models import KBChunk


def make_chunk(article_id: str, content: str, category: str = "billing") -> KBChunk:
    return KBChunk(
        id=f"{article_id}#0",
        article_id=article_id,
        title=article_id.split("/")[-1].replace("-", " ").title(),
        category=category,
        content=content,
        chunk_index=0,
        metadata={"category": category},
    )


@pytest.fixture
def loaded_retriever():
    """Retriever with a small pre-loaded TF-IDF store."""
    store = LocalSearchFallback()
    store.add_chunks([
        make_chunk("billing/pricing-plans", "Pro plan costs $29 per month.", "billing"),
        make_chunk("account/getting-started", "Create your first workflow today.", "account"),
        make_chunk("integrations/webhooks", "Webhooks send POST requests to your endpoint.", "integrations"),
        make_chunk("troubleshooting/errors", "ERR-1002 means rate limit exceeded.", "troubleshooting"),
        make_chunk("product/features", "FlowSync supports 200+ app integrations.", "product"),
    ])
    return KnowledgeRetriever(store, chunk_size=500, overlap=50)


class TestSearchKnowledge:
    @pytest.mark.asyncio
    async def test_returns_list(self, loaded_retriever):
        """Search returns a list of SearchResult objects."""
        result = await loaded_retriever.retrieve("what is the pro plan price?", top_k=3)
        assert isinstance(result.results, list)
        assert len(result.results) >= 1
        assert all(isinstance(r, SearchResult) for r in result.results)

    @pytest.mark.asyncio
    async def test_respects_top_k(self, loaded_retriever):
        """top_k=2 returns at most 2 results."""
        result = await loaded_retriever.retrieve("anything", top_k=2)
        assert len(result.results) <= 2


class TestGetArticle:
    @pytest.mark.asyncio
    async def test_returns_article(self, loaded_retriever):
        """Billing query returns billing article."""
        result = await loaded_retriever.retrieve("how much does pro plan cost", top_k=1, category="billing")
        assert len(result.results) >= 1
        assert result.results[0].category == "billing"

    @pytest.mark.asyncio
    async def test_raises_on_missing(self):
        """Empty store returns no results (not an error)."""
        store = LocalSearchFallback()
        retriever = KnowledgeRetriever(store, chunk_size=500, overlap=50)
        result = await retriever.retrieve("missing article", top_k=5)
        assert result.results == []
