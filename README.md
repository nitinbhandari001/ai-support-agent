# AI Support Agent

RAG-powered customer support agent for **FlowSync** (fictional SaaS), exposed as an MCP server and a FastAPI HTTP wrapper.

## Features

- **RAG pipeline** — Pinecone v8 (server-side embedding) with TF-IDF local fallback
- **Multi-provider AI** — Groq → Gemini → OpenRouter → heuristic fallback
- **10 MCP tools** — search KB, answer questions, manage tickets, escalate
- **Confidence-based escalation** — keyword triggers, low confidence, low KB score
- **Slack notifications** — escalations posted to configurable channel
- **23 KB articles** — billing, account, integrations, troubleshooting, product
- **31 tests** — retriever, responder, store, knowledge, API

---

## Quickstart

### 1. Install

```bash
cd ai-support-agent
py -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

### 2. Configure

```bash
cp .env.template .env
# Fill in PINECONE_API_KEY, GROQ_API_KEY, etc.
# Leave PINECONE_API_KEY empty to use local TF-IDF (no Pinecone account needed)
```

### 3. Ingest Knowledge Base

```bash
# With Pinecone:
py scripts/ingest_kb.py --kb-dir knowledge_base

# Dry-run (list articles only):
py scripts/ingest_kb.py --dry-run
```

### 4. Run

**MCP server** (for Claude Desktop):
```bash
py -m src.server
```

**FastAPI HTTP wrapper** (for testing):
```bash
py -m uvicorn src.api.app:app --port 8002 --reload
```

### 5. Demo

```bash
# Full RAG demo (5 sample questions):
py scripts/demo.py

# Interactive KB search:
py scripts/query_kb.py
```

---

## MCP Tool Reference

| Tool | Parameters | Description |
|------|-----------|-------------|
| `answer_question` | `question`, `customer_id?` | Full RAG → answer + escalation |
| `search_knowledge_base` | `query`, `top_k?`, `category?` | KB search |
| `list_articles` | `category?` | List all articles |
| `get_customer_context` | `customer_id` | Customer plan + history |
| `search_customers` | `email` | Find customer by email |
| `create_ticket` | `customer_id`, `subject`, `description`, `priority?` | New ticket |
| `update_ticket` | `ticket_id`, `status?`, `priority?`, `assigned_to?` | Update ticket |
| `get_ticket` | `ticket_id` | Fetch single ticket |
| `list_tickets` | `status?`, `limit?` | List tickets |
| `escalate_to_human` | `question`, `customer_id?`, `reason?` | Force escalate |

---

## API Reference (FastAPI, port 8002)

```
GET  /api/health
POST /api/support/ask        {"question": "...", "customer_id": "cust_001"}
GET  /api/support/search     ?q=reset+password&category=account
POST /api/tickets            {"customer_id":"...", "subject":"...", "description":"...", "priority":"high"}
GET  /api/tickets            ?status=open&limit=20
GET  /api/tickets/{id}
```

---

## Config Reference

Copy `.env.template` to `.env`:

| Variable | Required | Default | Notes |
|----------|----------|---------|-------|
| `PINECONE_API_KEY` | No | — | Empty = TF-IDF fallback |
| `PINECONE_INDEX_NAME` | No | `support-agent-kb` | |
| `GROQ_API_KEY` | No | — | Primary LLM provider |
| `GEMINI_API_KEY` | No | — | Secondary LLM provider |
| `OPENROUTER_API_KEY` | No | — | Tertiary fallback |
| `SLACK_BOT_TOKEN` | No | — | Escalation alerts |
| `SLACK_CHANNEL_ESCALATIONS` | No | `#support-escalations` | |
| `KB_PATH` | No | `./knowledge_base` | |
| `CHUNK_SIZE` | No | `500` | Chars per chunk |
| `CHUNK_OVERLAP` | No | `100` | Chars overlap |
| `TOP_K_RESULTS` | No | `5` | Articles per query |
| `CONFIDENCE_THRESHOLD` | No | `0.7` | Below = escalate |
| `FASTAPI_PORT` | No | `8002` | HTTP wrapper port |

---

## Testing

```bash
py -m pytest tests/ -v
# 31 tests: retriever (7), responder (6), pinecone_store (6), knowledge (4), api (8)
```

---

## Project Structure

```
ai-support-agent/
├── src/
│   ├── config.py          # Settings dataclass + singleton
│   ├── models.py          # Pydantic v2 models
│   ├── exceptions.py      # Exception hierarchy
│   ├── server.py          # FastMCP 3.0 MCP server
│   ├── api/app.py         # FastAPI HTTP wrapper
│   ├── services/
│   │   ├── ai.py          # Multi-provider LLM (Groq/Gemini/OpenRouter)
│   │   ├── pinecone_store.py  # Pinecone v8 + TF-IDF fallback
│   │   ├── retriever.py   # Chunking + RAG retrieval
│   │   ├── responder.py   # AI response + escalation
│   │   ├── slack.py       # Slack Block Kit notifications
│   │   └── ticket_store.py # In-memory ticket store
│   └── tools/
│       ├── knowledge.py   # MCP KB tools
│       ├── customer.py    # MCP customer tools
│       ├── tickets.py     # MCP ticket tools
│       └── support.py     # MCP answer + escalate tools
├── knowledge_base/        # 23 .md articles (5 categories)
├── scripts/               # ingest_kb, demo, query_kb, seed_tickets
├── tests/                 # 31 pytest tests
└── docs/architecture.md   # Mermaid diagrams + endpoint/config tables
```
