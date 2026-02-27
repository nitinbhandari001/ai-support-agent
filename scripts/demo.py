"""Full RAG demo: shows KB stats + 5 sample questions through the pipeline."""
from __future__ import annotations
import asyncio
from dotenv import load_dotenv

load_dotenv()

QUESTIONS = [
    ("How do I reset my password?", None),
    ("What's included in the Pro plan?", None),
    ("My webhook isn't triggering. How do I debug it?", None),
    ("How do I export my workflow data?", None),
    ("I want to speak to a manager about a billing dispute", "cust_001"),  # escalation trigger
]


async def run() -> None:
    from src.config import get_settings, configure_logging
    from src.services import ServiceContainer

    settings = get_settings()
    configure_logging("WARNING")
    container = ServiceContainer(settings)
    await container.startup()

    # Ingest KB if using local store
    from src.services.pinecone_store import PineconeStore, LocalSearchFallback
    if isinstance(container.store, LocalSearchFallback):
        print("Ingesting KB locally (no Pinecone key)...")
        await container.retriever.ingest_knowledge_base(settings.kb_path)
    else:
        print("Using Pinecone. Make sure you've run: py scripts/ingest_kb.py")

    # KB stats
    stats = await container.store.get_stats()
    print(f"\nKB stats: {stats}\n")
    print("=" * 60)

    results_summary = []
    for i, (question, customer_id) in enumerate(QUESTIONS, 1):
        print(f"\nQuestion {i}/{len(QUESTIONS)}: {question}")
        if customer_id:
            print(f"Customer: {customer_id}")
        print("-" * 40)

        retrieval = await container.retriever.retrieve(question, top_k=settings.top_k_results)
        print(f"Retrieved {len(retrieval.results)} articles:")
        for r in retrieval.results:
            print(f"  - [{r.category}] {r.title} (score={r.score:.3f})")

        from src.tools.customer import _CUSTOMERS, _BY_EMAIL
        customer = _CUSTOMERS.get(customer_id or "") or _BY_EMAIL.get(customer_id or "")
        response = await container.responder.generate_response(question, retrieval.results, customer)

        print(f"\nAI Response (confidence={response.confidence:.0%}):")
        print(response.answer[:500])
        if response.sources:
            print(f"\nSources: {', '.join(response.sources)}")
        if response.should_escalate:
            print(f"ESCALATED: {response.escalation_reason}")

        results_summary.append({
            "q": question,
            "confidence": response.confidence,
            "escalated": response.should_escalate,
            "articles": len(retrieval.results),
        })
        print("=" * 60)

    print("\nSummary:")
    for r in results_summary:
        flag = " [ESCALATED]" if r["escalated"] else ""
        print(f"  - {r['q'][:50]}: {r['confidence']:.0%} confidence, {r['articles']} articles{flag}")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
