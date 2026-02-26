# Knowledge Base

Place support documentation here before running ingestion.

## Supported Formats
- `.md` — Markdown articles (preferred)
- `.txt` — Plain text
- `.json` — Structured articles: `{"title": "...", "content": "..."}`

## Directory Structure
```
knowledge_base/
  getting-started/
    quickstart.md
    installation.md
  billing/
    plans.md
    refunds.md
  api/
    authentication.md
    rate-limits.md
  troubleshooting/
    common-errors.md
```

## Ingestion

After adding documents:
```bash
python scripts/ingest_kb.py --kb-dir knowledge_base
```

This will:
1. Load all documents recursively
2. Chunk into ~500 char segments with overlap
3. Generate embeddings via Anthropic API
4. Upsert into Pinecone index

## Re-ingestion

Safe to re-run — upsert is idempotent. Delete vectors first for clean re-index:
```bash
# Wipe and re-ingest
python scripts/ingest_kb.py --kb-dir knowledge_base --wipe
```
