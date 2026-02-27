"""Pinecone v8 vector store with TF-IDF local fallback."""
from __future__ import annotations
from typing import Optional
import structlog
from src.models import KBChunk, SearchResult

log = structlog.get_logger(__name__)

_NAMESPACE = "knowledge-base"


# ---------------------------------------------------------------------------
# Local TF-IDF fallback (no Pinecone key needed)
# ---------------------------------------------------------------------------

class LocalSearchFallback:
    """TF-IDF in-memory search for when Pinecone is unavailable."""

    def __init__(self) -> None:
        self._chunks: list[KBChunk] = []
        self._vectorizer = None
        self._matrix = None

    def add_chunks(self, chunks: list[KBChunk]) -> None:
        self._chunks.extend(chunks)
        self._rebuild()

    def _rebuild(self) -> None:
        if not self._chunks:
            return
        from sklearn.feature_extraction.text import TfidfVectorizer
        self._vectorizer = TfidfVectorizer(stop_words="english")
        self._matrix = self._vectorizer.fit_transform([c.content for c in self._chunks])

    async def search(self, query: str, top_k: int = 5, category: Optional[str] = None) -> list[SearchResult]:
        if not self._chunks or self._vectorizer is None:
            return []
        from sklearn.metrics.pairwise import cosine_similarity
        import numpy as np
        q_vec = self._vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self._matrix)[0]
        idx_sorted = np.argsort(scores)[::-1]
        results = []
        for i in idx_sorted:
            chunk = self._chunks[i]
            if category and chunk.category != category:
                continue
            results.append(SearchResult(
                chunk_id=chunk.id,
                article_id=chunk.article_id,
                title=chunk.title,
                category=chunk.category,
                content=chunk.content,
                score=float(scores[i]),
            ))
            if len(results) >= top_k:
                break
        return results

    def clear(self) -> None:
        self._chunks = []
        self._vectorizer = None
        self._matrix = None

    def get_stats(self) -> dict:
        return {"total_chunks": len(self._chunks), "backend": "local-tfidf"}


# ---------------------------------------------------------------------------
# Pinecone v8 store
# ---------------------------------------------------------------------------

class PineconeStore:
    """Pinecone v8 with integrated embedding (server-side)."""

    def __init__(self, api_key: str, index_name: str, cloud: str, region: str,
                 embed_model: str, embed_field: str) -> None:
        self._api_key = api_key
        self._index_name = index_name
        self._cloud = cloud
        self._region = region
        self._embed_model = embed_model
        self._embed_field = embed_field
        self._index = None
        self._pc = None

    async def ensure_index(self) -> None:
        """Create index with integrated embedding if it doesn't exist."""
        from pinecone import Pinecone, CloudProvider, AwsRegion, IndexEmbed, EmbedModel
        self._pc = Pinecone(api_key=self._api_key)
        if not self._pc.has_index(self._index_name):
            log.info("pinecone_creating_index", name=self._index_name)
            self._pc.create_index_for_model(
                name=self._index_name,
                cloud=CloudProvider.AWS,
                region=AwsRegion.US_EAST_1,
                embed=IndexEmbed(
                    model=EmbedModel.Multilingual_E5_Large,
                    field_map={"text": self._embed_field},
                ),
            )
        self._index = self._pc.Index(name=self._index_name)
        log.info("pinecone_connected", index=self._index_name)

    async def upsert_chunks(self, chunks: list[KBChunk]) -> None:
        """Upsert text chunks — Pinecone embeds server-side."""
        if self._index is None:
            log.warning("pinecone_index_not_ready_skipping_upsert")
            return
        records = [
            {
                "_id": chunk.id,
                self._embed_field: chunk.content,
                "article_id": chunk.article_id,
                "title": chunk.title,
                "category": chunk.category,
                "chunk_index": chunk.chunk_index,
            }
            for chunk in chunks
        ]
        self._index.upsert_records(_NAMESPACE, records)

    async def search(self, query: str, top_k: int = 5, category: Optional[str] = None) -> list[SearchResult]:
        """Search using natural language — Pinecone embeds query server-side."""
        if self._index is None:
            log.warning("pinecone_index_not_ready_returning_empty")
            return []
        filter_dict = {"category": {"$eq": category}} if category else None
        response = self._index.search(
            namespace=_NAMESPACE,
            query={"top_k": top_k, "inputs": {"text": query}},
            filter=filter_dict,
        )
        return [self._to_result(hit) for hit in response["result"]["hits"]]

    async def delete_namespace(self) -> None:
        if self._index:
            self._index.delete(delete_all=True, namespace=_NAMESPACE)

    async def get_stats(self) -> dict:
        if self._index is None:
            return {"error": "not_connected"}
        return self._index.describe_index_stats()

    def _to_result(self, hit: dict) -> SearchResult:
        fields = hit.get("fields", {})
        return SearchResult(
            chunk_id=hit["_id"],
            article_id=fields.get("article_id", ""),
            title=fields.get("title", ""),
            category=fields.get("category", ""),
            content=fields.get(self._embed_field, ""),
            score=hit.get("_score", 0.0),
        )


def build_store(settings) -> "PineconeStore | LocalSearchFallback":
    """Return PineconeStore if key present, else LocalSearchFallback."""
    if settings.pinecone_api_key:
        return PineconeStore(
            api_key=settings.pinecone_api_key,
            index_name=settings.pinecone_index_name,
            cloud=settings.pinecone_cloud,
            region=settings.pinecone_region,
            embed_model=settings.pinecone_embed_model,
            embed_field=settings.pinecone_embed_field,
        )
    log.warning("pinecone_unavailable_using_tfidf")
    return LocalSearchFallback()
