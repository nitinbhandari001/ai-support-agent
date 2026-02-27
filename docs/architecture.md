# Architecture — AI Support Agent

## Overview

RAG-powered customer support agent exposed as an MCP server, with an optional FastAPI HTTP wrapper for testing and integration.

---

## Component Diagram

```
┌─────────────────────────────────────────────────────┐
│                   Clients                           │
│  MCP Host (Claude Desktop)  │  FastAPI HTTP (curl)  │
└──────────────┬──────────────┴──────────┬────────────┘
               │                         │
    ┌──────────▼─────────────────────────▼──────────┐
    │              src/server.py (FastMCP 3.0)       │
    │   @mcp.tool: search_kb, answer_question,       │
    │   get_customer, create_ticket, escalate        │
    └──────────────────────┬────────────────────────┘
                           │
    ┌──────────────────────▼────────────────────────┐
    │            ServiceContainer                    │
    │  ai  │  retriever  │  responder  │  tickets    │
    │  slack  │  store                              │
    └──┬──────────┬─────────────┬──────────┬───────┘
       │          │             │          │
   AIService  KnowledgeR-   SupportR-  TicketStore
   (Groq →   etriever       esponder   (in-memory)
   Gemini →  (RAG)          (LLM +     asyncio.Lock
   OpenR →                  escalation)
   heuristic)
       │          │
   LLMProvider  VectorStore
   (openai compat  ┌─── PineconeStore (prod)
    client)        └─── LocalSearchFallback (dev/test)
                          (TF-IDF / scikit-learn)
```

---

## RAG Pipeline Flow

```
Customer Question
       │
       ▼
KnowledgeRetriever.retrieve(query, top_k=5)
       │
       ├─► VectorStore.search(query, top_k=10)
       │         ├─ PineconeStore: server-side embedding + ANN search
       │         └─ LocalSearchFallback: TF-IDF cosine similarity
       │
       ├─► Deduplicate by article_id (keep highest score per article)
       │
       └─► RetrievalResult (ranked SearchResult[])
                 │
                 ▼
       SupportResponder.generate_response(query, chunks, customer?)
                 │
                 ├─► Build prompt: KB context + customer context
                 ├─► AIService.call_llm(system, user)
                 │       ├─ Groq llama-3.1-8b-instant
                 │       ├─ Gemini gemini-2.0-flash
                 │       ├─ OpenRouter llama-3.1-8b-instruct:free
                 │       └─ None → template fallback
                 │
                 ├─► Parse JSON {answer, confidence, sources, suggested_actions}
                 │
                 └─► _check_escalation()
                         ├─ escalation keyword in query? → escalate
                         ├─ confidence < threshold (0.7)? → escalate
                         └─ top KB score < 0.5? → escalate
                                   │
                                   ▼
                          SupportResponse (+ SlackNotifier if escalated)
```

---

## Escalation Decision Tree

```
Is "manager/lawsuit/refund/cancel/escalate..." in query?
    YES → escalate("Customer requested human assistance")
    NO ↓
Is AI confidence < 0.7?
    YES → escalate("Low AI confidence (X%)")
    NO ↓
Is top KB article score < 0.5?
    YES → escalate("No sufficiently relevant KB articles")
    NO → return answer, no escalation
```

---

## Knowledge Base Chunking

```
Article (.md)
    │
    ▼
Split on "\n\n" (paragraph boundaries)
    │
    ├─► Short para fits in chunk_size → accumulate
    │
    ├─► Para overflows → flush current chunk, add overlap tail
    │       overlap = last N chars of current chunk
    │
    └─► Para alone > chunk_size → hard-split at chunk_size intervals
    │
    ▼
Each chunk prefixed: "[Article Title]\n{content}"
Metadata: article_id, category, title, chunk_index, total_chunks
```

---

## MCP Tools

| Tool | Description |
|------|-------------|
| `search_knowledge_base(query, top_k?, category?)` | Search KB, return ranked articles |
| `list_articles(category?)` | List article titles and categories |
| `get_customer_context(customer_id)` | Fetch customer plan, history |
| `search_customers(email)` | Find customer by email |
| `create_ticket(customer_id, subject, description, priority?)` | Create support ticket |
| `update_ticket(ticket_id, status?, priority?, assigned_to?)` | Update ticket fields |
| `get_ticket(ticket_id)` | Get single ticket |
| `list_tickets(status?, limit?)` | List tickets with optional filter |
| `answer_question(question, customer_id?)` | Full RAG pipeline → answer + escalation |
| `escalate_to_human(question, customer_id?, reason?)` | Force escalate + create ticket |

---

## FastAPI Endpoints (port 8002)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Service status, ticket count, AI provider count |
| POST | `/api/support/ask` | `{question, customer_id?}` → SupportResponse |
| GET | `/api/support/search` | `?q=...&category=...` → ranked KB results |
| POST | `/api/tickets` | Create ticket, returns 201 |
| GET | `/api/tickets` | List tickets `?status=...&limit=N` |
| GET | `/api/tickets/{id}` | Get ticket by ID, 404 if missing |

---

## Configuration (`.env`)

| Key | Default | Purpose |
|-----|---------|---------|
| `PINECONE_API_KEY` | — | Pinecone API key (empty = TF-IDF fallback) |
| `PINECONE_INDEX_NAME` | `support-agent-kb` | Pinecone index name |
| `PINECONE_CLOUD` | `aws` | Cloud provider |
| `PINECONE_REGION` | `us-east-1` | AWS region |
| `GROQ_API_KEY` | — | Groq LLM provider |
| `GEMINI_API_KEY` | — | Gemini LLM provider |
| `OPENROUTER_API_KEY` | — | OpenRouter fallback |
| `SLACK_BOT_TOKEN` | — | Slack escalation notifications |
| `SLACK_CHANNEL_ESCALATIONS` | `#support-escalations` | Target channel |
| `KB_PATH` | `./knowledge_base` | Knowledge base directory |
| `CHUNK_SIZE` | `500` | Max chars per chunk |
| `CHUNK_OVERLAP` | `100` | Overlap between consecutive chunks |
| `TOP_K_RESULTS` | `5` | Articles per query |
| `CONFIDENCE_THRESHOLD` | `0.7` | Below this → escalate |
| `FASTAPI_PORT` | `8002` | HTTP wrapper port |
