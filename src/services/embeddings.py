"""Text embedding generation."""
import anthropic
from ..config import Config


class EmbeddingService:
    """Generate embeddings using Anthropic API."""

    def __init__(self, config: Config) -> None:
        self.client = anthropic.Anthropic(api_key=config.anthropic_api_key)

    def embed(self, text: str) -> list[float]:
        """Embed a single text string. Returns vector."""
        raise NotImplementedError("TODO")

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts. Returns list of vectors."""
        raise NotImplementedError("TODO")
