"""RAG retrieval: chunking, ingestion, deduplication."""
from __future__ import annotations
import pathlib
import structlog
from src.models import KBArticle, KBChunk, SearchResult, RetrievalResult
from src.services.pinecone_store import PineconeStore, LocalSearchFallback

log = structlog.get_logger(__name__)

Store = PineconeStore | LocalSearchFallback


def chunk_article(article: KBArticle, chunk_size: int = 500, overlap: int = 100) -> list[KBChunk]:
    """Split article into overlapping chunks, preserving paragraph boundaries."""
    # Prefix every chunk with the article title for better retrieval
    prefix = f"[{article.title}]\n"
    paragraphs = [p.strip() for p in article.content.split("\n\n") if p.strip()]

    chunks: list[KBChunk] = []
    current = prefix
    chunk_idx = 0

    for para in paragraphs:
        candidate = (current + "\n\n" + para) if current != prefix else (current + para)
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current != prefix:
                chunks.append(_make_chunk(article, current.strip(), chunk_idx))
                chunk_idx += 1
                # overlap: take last `overlap` chars of current as start of next
                overlap_text = current[-overlap:] if len(current) > overlap else current
                current = prefix + overlap_text + "\n\n" + para
            else:
                # single paragraph exceeds chunk_size — hard split
                for start in range(0, len(para), chunk_size - overlap):
                    text = prefix + para[start:start + chunk_size]
                    chunks.append(_make_chunk(article, text.strip(), chunk_idx))
                    chunk_idx += 1
                current = prefix

    if current.strip() and current != prefix:
        chunks.append(_make_chunk(article, current.strip(), chunk_idx))

    # Annotate total_chunks
    total = len(chunks)
    return [c.model_copy(update={"metadata": {**c.metadata, "total_chunks": total}}) for c in chunks]


def _make_chunk(article: KBArticle, content: str, idx: int) -> KBChunk:
    return KBChunk(
        id=f"{article.id}#chunk-{idx}",
        article_id=article.id,
        title=article.title,
        category=article.category,
        content=content,
        chunk_index=idx,
        metadata={"category": article.category, "title": article.title, "article_id": article.id},
    )


class KnowledgeRetriever:
    def __init__(self, store: Store, chunk_size: int = 500, overlap: int = 100) -> None:
        self._store = store
        self._chunk_size = chunk_size
        self._overlap = overlap

    async def retrieve(self, query: str, top_k: int = 5, category: str | None = None) -> RetrievalResult:
        """Search + deduplicate by article_id."""
        results = await self._store.search(query, top_k=top_k * 2, category=category)
        seen: dict[str, SearchResult] = {}
        for r in results:
            if r.article_id not in seen or r.score > seen[r.article_id].score:
                seen[r.article_id] = r
        deduped = sorted(seen.values(), key=lambda x: x.score, reverse=True)[:top_k]
        return RetrievalResult(query=query, results=deduped, total_found=len(results))

    async def ingest_knowledge_base(self, kb_path: str) -> int:
        """Read all .md files, chunk, and upsert to store."""
        base = pathlib.Path(kb_path)
        md_files = list(base.rglob("*.md"))
        log.info("kb_ingest_start", articles=len(md_files), path=kb_path)

        # Clear and re-ingest
        if isinstance(self._store, PineconeStore):
            await self._store.delete_namespace()
        elif isinstance(self._store, LocalSearchFallback):
            self._store.clear()

        total_chunks = 0
        for md_file in md_files:
            category = md_file.parent.name
            if category == "knowledge_base":
                continue
            article_id = f"{category}/{md_file.stem}"
            content = md_file.read_text(encoding="utf-8")
            # Extract title from first # heading
            title = md_file.stem.replace("-", " ").title()
            for line in content.splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            article = KBArticle(id=article_id, title=title, category=category, content=content)
            chunks = chunk_article(article, self._chunk_size, self._overlap)
            if isinstance(self._store, PineconeStore):
                await self._store.upsert_chunks(chunks)
            else:
                self._store.add_chunks(chunks)
            total_chunks += len(chunks)
            log.info("kb_article_ingested", article=article_id, chunks=len(chunks))

        log.info("kb_ingest_complete", total_chunks=total_chunks, articles=len(md_files))
        return total_chunks
