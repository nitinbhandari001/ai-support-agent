"""Tests for LocalSearchFallback (TF-IDF) — Pinecone path tested via integration."""
from __future__ import annotations
import pytest
from src.models import KBChunk
from src.services.pinecone_store import LocalSearchFallback, build_store


def make_chunk(id: str, content: str, category: str = "billing") -> KBChunk:
    return KBChunk(
        id=id,
        article_id=id.split("#")[0],
        title=id.split("#")[0].split("/")[-1].replace("-", " ").title(),
        category=category,
        content=content,
        chunk_index=0,
        metadata={"category": category},
    )


# ---------------------------------------------------------------------------
# LocalSearchFallback basic tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_local_store_returns_empty_before_ingestion(local_store):
    """No chunks loaded → search returns empty list."""
    results = await local_store.search("any query")
    assert results == []


@pytest.mark.asyncio
async def test_local_store_search_returns_results(local_store):
    """After adding chunks, relevant query returns matches."""
    chunks = [
        make_chunk("billing/pricing-plans#0", "Pro plan costs $29 per month with unlimited runs."),
        make_chunk("account/getting-started#0", "Create your first workflow in the dashboard."),
        make_chunk("integrations/webhooks#0", "Webhooks send HTTP POST to your endpoint."),
    ]
    local_store.add_chunks(chunks)
    results = await local_store.search("how much does pro plan cost", top_k=2)
    assert len(results) >= 1
    assert results[0].article_id == "billing/pricing-plans"


@pytest.mark.asyncio
async def test_local_store_category_filter(local_store):
    """Category filter returns only matching category results."""
    chunks = [
        make_chunk("billing/invoice#0", "Invoice shows all charges", category="billing"),
        make_chunk("account/settings#0", "Manage account in settings panel", category="account"),
    ]
    local_store.add_chunks(chunks)
    results = await local_store.search("account settings", top_k=5, category="account")
    assert all(r.category == "account" for r in results)


@pytest.mark.asyncio
async def test_local_store_clear_resets(local_store):
    """After clear(), store returns empty results."""
    chunks = [make_chunk("billing/x#0", "some billing content")]
    local_store.add_chunks(chunks)
    assert await local_store.search("billing") != []
    local_store.clear()
    assert await local_store.search("billing") == []


def test_local_store_get_stats(local_store):
    """get_stats() returns total_chunks count."""
    chunks = [make_chunk(f"a/b#chunk-{i}", f"content {i}") for i in range(3)]
    local_store.add_chunks(chunks)
    stats = local_store.get_stats()
    assert stats["total_chunks"] == 3
    assert stats["backend"] == "local-tfidf"


# ---------------------------------------------------------------------------
# build_store factory
# ---------------------------------------------------------------------------

def test_build_store_returns_local_without_key():
    """No Pinecone key → LocalSearchFallback returned."""
    from src.config import Settings
    settings = Settings(
        pinecone_api_key="",
        pinecone_index_name="test",
        pinecone_cloud="aws",
        pinecone_region="us-east-1",
        pinecone_embed_model="multilingual-e5-large",
        pinecone_embed_field="chunk_text",
    )
    store = build_store(settings)
    assert isinstance(store, LocalSearchFallback)
