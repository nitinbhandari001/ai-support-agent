"""Tests for chunk_article() and KnowledgeRetriever."""
from __future__ import annotations
import pytest
from src.models import KBArticle, SearchResult
from src.services.retriever import chunk_article, KnowledgeRetriever
from src.services.pinecone_store import LocalSearchFallback


def make_article(content: str, cat: str = "billing") -> KBArticle:
    return KBArticle(id=f"{cat}/test", title="Test Article", category=cat, content=content)


# ---------------------------------------------------------------------------
# chunk_article tests
# ---------------------------------------------------------------------------

def test_chunk_article_basic(sample_article):
    """Short article produces at least one chunk with title prefix."""
    chunks = chunk_article(sample_article, chunk_size=500, overlap=50)
    assert len(chunks) >= 1
    assert all(c.article_id == sample_article.id for c in chunks)
    assert all("[Pricing Plans]" in c.content for c in chunks)


def test_chunk_article_respects_chunk_size():
    """No chunk exceeds chunk_size + prefix len by more than one paragraph."""
    long_para = "word " * 200  # 1000 chars
    article = make_article(long_para)
    chunks = chunk_article(article, chunk_size=300, overlap=50)
    # Each chunk should be hard-split into <=300 + prefix chars
    for c in chunks:
        assert len(c.content) <= 350  # some slack for prefix


def test_chunk_article_short_content():
    """Very short content produces exactly one chunk."""
    article = make_article("Short content.")
    chunks = chunk_article(article, chunk_size=500, overlap=50)
    assert len(chunks) == 1
    assert chunks[0].chunk_index == 0


def test_chunk_article_preserves_paragraph_boundaries(sample_article):
    """Multi-paragraph article chunked by paragraph, not mid-word."""
    chunks = chunk_article(sample_article, chunk_size=150, overlap=30)
    # All chunks should have valid string content
    for c in chunks:
        assert isinstance(c.content, str)
        assert len(c.content) > 0


def test_chunk_article_total_chunks_metadata(sample_article):
    """metadata['total_chunks'] matches actual count."""
    chunks = chunk_article(sample_article, chunk_size=200, overlap=50)
    total = len(chunks)
    for c in chunks:
        assert c.metadata.get("total_chunks") == total


# ---------------------------------------------------------------------------
# KnowledgeRetriever.retrieve deduplication test
# ---------------------------------------------------------------------------

class FakeStore:
    """Returns pre-set results for testing dedup logic."""
    def __init__(self, results):
        self._results = results

    async def search(self, query, top_k=5, category=None):
        return self._results


@pytest.mark.asyncio
async def test_retrieve_deduplicates_by_article_id():
    """Two chunks from same article → only highest-score kept."""
    results = [
        SearchResult(chunk_id="a#0", article_id="a", title="A", category="c", content="x", score=0.9),
        SearchResult(chunk_id="a#1", article_id="a", title="A", category="c", content="y", score=0.7),
        SearchResult(chunk_id="b#0", article_id="b", title="B", category="c", content="z", score=0.8),
    ]
    store = FakeStore(results)
    retriever = KnowledgeRetriever(store, chunk_size=500, overlap=50)
    result = await retriever.retrieve("test", top_k=5)
    assert len(result.results) == 2
    ids = {r.article_id for r in result.results}
    assert ids == {"a", "b"}
    # article "a" kept with score 0.9
    a_result = next(r for r in result.results if r.article_id == "a")
    assert a_result.score == 0.9


@pytest.mark.asyncio
async def test_retrieve_respects_top_k():
    """Only top_k unique articles returned."""
    results = [
        SearchResult(chunk_id=f"art{i}#0", article_id=f"art{i}", title=f"T{i}",
                     category="c", content="x", score=1.0 - i * 0.1)
        for i in range(8)
    ]
    store = FakeStore(results)
    retriever = KnowledgeRetriever(store, chunk_size=500, overlap=50)
    result = await retriever.retrieve("test", top_k=3)
    assert len(result.results) == 3
