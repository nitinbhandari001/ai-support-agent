"""Interactive CLI to test KB search."""
from __future__ import annotations
import asyncio
from dotenv import load_dotenv

load_dotenv()


async def run() -> None:
    from src.config import get_settings, configure_logging
    from src.services.pinecone_store import build_store, PineconeStore
    from src.services.retriever import KnowledgeRetriever

    settings = get_settings()
    configure_logging("WARNING")  # quiet for interactive use

    store = build_store(settings)
    retriever = KnowledgeRetriever(store, settings.chunk_size, settings.chunk_overlap)

    if isinstance(store, PineconeStore):
        await store.ensure_index()
        print("Connected to Pinecone.")
    else:
        print("No Pinecone key — loading local TF-IDF (ingest first)...")
        await retriever.ingest_knowledge_base(settings.kb_path)
        print("Local index ready.")

    category_filter = None
    print("\nFlowSync KB Search — type a question, /category <name>, or /quit\n")

    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not line:
            continue
        if line == "/quit":
            print("Bye!")
            break
        if line.startswith("/category "):
            category_filter = line.split(" ", 1)[1].strip() or None
            print(f"Category filter: {category_filter or 'none'}")
            continue
        if line == "/category":
            category_filter = None
            print("Category filter cleared.")
            continue

        result = await retriever.retrieve(line, top_k=5, category=category_filter)
        if not result.results:
            print("No results found.\n")
            continue
        print(f"\n{len(result.results)} result(s):\n")
        for i, r in enumerate(result.results, 1):
            print(f"{i}. [{r.category.upper()}] {r.title}  score={r.score:.3f}")
            print(f"   {r.content[:250].strip()}...\n")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
