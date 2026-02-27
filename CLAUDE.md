# AI Support Agent — CLAUDE.md

**Status: Implemented**

## What This Is

RAG support agent for FlowSync (fictional SaaS). Pinecone v8 integrated embedding + multi-provider AI + FastMCP 3.0 MCP server + FastAPI HTTP wrapper.

## Package Layout

```
src/
  config.py          get_settings() singleton, Settings frozen dataclass
  models.py          KBArticle, KBChunk, SearchResult, Ticket, SupportResponse
  exceptions.py      SupportAgentError hierarchy
  server.py          FastMCP server (port stdio), 10 MCP tools
  api/app.py         FastAPI wrapper (port 8002)
  services/
    ai.py            LLMProvider + AIService.from_settings() + call_llm()
    pinecone_store.py  PineconeStore (v8) + LocalSearchFallback (TF-IDF)
    retriever.py     chunk_article() + KnowledgeRetriever
    responder.py     SupportResponder + escalation logic
    slack.py         SlackNotifier + structlog fallback
    ticket_store.py  TicketStore (async dict + Lock)
    __init__.py      ServiceContainer
  tools/
    knowledge.py     search_knowledge_base, list_articles
    customer.py      get_customer_context, search_customers
    tickets.py       create/update/get/list ticket
    support.py       answer_question, escalate_to_human
```

## Commands

```bash
# Activate venv
.venv\Scripts\activate

# Install
pip install -e ".[dev]"

# Ingest KB
py scripts/ingest_kb.py --kb-dir knowledge_base

# MCP server
py -m src.server

# FastAPI server
py -m uvicorn src.api.app:app --port 8002 --reload

# Demo
py scripts/demo.py

# Interactive KB search
py scripts/query_kb.py

# Seed tickets
py scripts/seed_tickets.py --count 15

# Tests
py -m pytest tests/ -v
```

## Key Decisions

- `LocalSearchFallback.search()` is `async` (matches PineconeStore interface)
- `ServiceContainer.startup()` catches Pinecone init failures — app runs without Pinecone
- Escalation: keyword match OR confidence < 0.7 OR top_score < 0.5
- `structlog` configured without `add_logger_name` processor (incompatible with PrintLogger on Windows)
- `KnowledgeRetriever.retrieve()` deduplicates by article_id (keeps highest-score chunk)
- Tests use `app.router.lifespan_context(app)` to trigger FastAPI lifespan

## Test Count

31 tests: retriever (7), responder (6), pinecone_store (6), knowledge (4), api (8)
