# ai-support-agent

RAG-powered support agent with MCP server. Answers customer questions from a Pinecone knowledge base and escalates to humans via Slack.

## Stack
- Python 3.10+
- FastMCP (mcp>=1.26)
- Anthropic Claude
- Pinecone (vector store)
- LangChain + langchain-anthropic
- FastAPI + uvicorn (REST API)
- Slack SDK (escalation)

## Architecture
```
src/
  server.py          # FastMCP server entry point
  config.py          # Settings from env vars
  tools/
    knowledge.py     # MCP tools: search knowledge base
    customer.py      # MCP tools: look up customer info
    tickets.py       # MCP tools: create/update tickets
    escalation.py    # MCP tools: escalate to human agent
  services/
    pinecone_store.py  # Pinecone upsert/query wrapper
    embeddings.py      # Text → vector embeddings
    ai.py              # Anthropic client helpers
    slack.py           # Slack message sender
```

## Key Files
- `src/server.py` — FastMCP app + FastAPI app
- `src/services/pinecone_store.py` — All vector DB operations
- `scripts/ingest_kb.py` — One-time knowledge base ingestion

## Conventions
- All MCP tools decorated with `@mcp.tool()`
- Embedding model: text-embedding-3-small (or claude embeddings)
- Use structlog for logging
- Ticket IDs are UUIDs

## Commands
```bash
# Activate venv
.venv\Scripts\activate

# Ingest knowledge base
python scripts/ingest_kb.py

# Run MCP + API server
python -m ai_support_agent.server

# Run tests
pytest tests/
```

## Status
Scaffold only — all methods raise NotImplementedError.
