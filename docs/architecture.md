# Architecture — ai-support-agent

## Overview

RAG-powered support agent: customer questions → Pinecone KB search → Claude answer → optional Slack escalation.

## Component Diagram

```
Customer / Claude (MCP client)
       │
       │ MCP protocol / REST
       ▼
 FastMCP + FastAPI Server (server.py)
       │
  ┌────┴─────────────────────────┐
  │           Tools              │
  │  knowledge | customer        │
  │  tickets   | escalation      │
  └────┬─────────────────────────┘
       │
  ┌────┴──────────────────┐
  │       Services        │
  │  pinecone_store.py ──►│──► Pinecone (vector DB)
  │  embeddings.py ───────│──► Anthropic Embeddings
  │  ai.py ───────────────│──► Anthropic Claude
  │  slack.py ────────────│──► Slack API
  └───────────────────────┘
```

## RAG Flow

1. Customer submits question
2. `search_knowledge` tool embeds question → queries Pinecone
3. Top-K chunks retrieved
4. `AIClient.answer_question(question, chunks)` → Claude generates answer
5. If confidence low → `escalate_ticket` → Slack alert

## Data Stores

| Store | Purpose |
|-------|---------|
| Pinecone | Knowledge base vectors |
| PostgreSQL | Tickets, customers |
| Redis | Session cache, rate limits |

## TODO
- [ ] Implement PineconeStore
- [ ] Implement EmbeddingService
- [ ] Ingest sample KB docs
- [ ] Add FastAPI health endpoint
- [ ] Add confidence threshold for escalation
