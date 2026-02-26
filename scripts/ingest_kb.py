"""Ingest knowledge base documents into Pinecone."""
from __future__ import annotations
import argparse
from pathlib import Path
from typing import Any


def load_documents(kb_dir: Path) -> list[dict[str, Any]]:
    """Load all docs from knowledge_base dir.

    Args:
        kb_dir: Path to knowledge_base/ folder.

    Returns:
        List of dicts with id, title, content.
    """
    raise NotImplementedError("TODO")


def chunk_document(doc: dict[str, Any], chunk_size: int = 500) -> list[dict[str, Any]]:
    """Split doc into overlapping chunks.

    Args:
        doc: Document with content field.
        chunk_size: Target chunk size in characters.

    Returns:
        List of chunk dicts with id, text, metadata.
    """
    raise NotImplementedError("TODO")


def ingest(kb_dir: Path) -> None:
    """Full pipeline: load -> chunk -> embed -> upsert."""
    raise NotImplementedError("TODO")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kb-dir", default="knowledge_base")
    args = parser.parse_args()
    ingest(Path(args.kb_dir))
    print("Ingestion complete.")


if __name__ == "__main__":
    main()
