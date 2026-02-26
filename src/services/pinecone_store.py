"""Pinecone vector store wrapper."""
from typing import Any
from ..config import Config


class PineconeStore:
    """Manage vectors in Pinecone index."""

    def __init__(self, config: Config) -> None:
        """Initialise Pinecone client and connect to index."""
        self.config = config
        self._index = None  # TODO: pinecone.Index(config.pinecone_index_name)

    def upsert(self, vectors: list[dict[str, Any]]) -> None:
        """Upsert vectors. Each item: {id, values, metadata}."""
        raise NotImplementedError("TODO")

    def query(self, vector: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        """Query nearest neighbors. Returns matches with id, score, metadata."""
        raise NotImplementedError("TODO")

    def delete(self, ids: list[str]) -> None:
        """Delete vectors by ID."""
        raise NotImplementedError("TODO")
