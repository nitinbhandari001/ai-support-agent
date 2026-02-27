"""Ingest knowledge base into Pinecone (or local TF-IDF fallback)."""
from __future__ import annotations
import argparse
import asyncio
import time
import pathlib
from dotenv import load_dotenv

load_dotenv()


async def run(kb_path: str, dry_run: bool) -> None:
    from src.config import get_settings, configure_logging
    from src.services.pinecone_store import build_store, PineconeStore
    from src.services.retriever import KnowledgeRetriever

    settings = get_settings()
    configure_logging(settings.log_level)

    # Count articles
    base = pathlib.Path(kb_path)
    articles = [f for f in base.rglob("*.md") if f.parent.name != base.name]
    print(f"Found {len(articles)} articles in {kb_path}")

    if dry_run:
        for f in sorted(articles):
            print(f"  [dry-run] {f.relative_to(base)}")
        return

    store = build_store(settings)
    retriever = KnowledgeRetriever(store, settings.chunk_size, settings.chunk_overlap)

    if isinstance(store, PineconeStore):
        await store.ensure_index()
        backend = "Pinecone"
    else:
        backend = "local TF-IDF"

    print(f"Using backend: {backend}")
    start = time.time()
    total = await retriever.ingest_knowledge_base(kb_path)
    elapsed = time.time() - start
    print(f"Ingested {len(articles)} articles, {total} chunks in {elapsed:.1f}s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest KB articles into vector store")
    parser.add_argument("--kb-dir", default="./knowledge_base", help="Path to knowledge_base/")
    parser.add_argument("--dry-run", action="store_true", help="List files without ingesting")
    args = parser.parse_args()
    asyncio.run(run(args.kb_dir, args.dry_run))


if __name__ == "__main__":
    main()
