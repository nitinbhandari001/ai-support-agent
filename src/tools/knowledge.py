"""MCP tools for knowledge base search."""
from typing import Any
from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register knowledge tools."""

    @mcp.tool()
    def search_knowledge(query: str, top_k: int = 5) -> list[dict[str, Any]]:
        """Search knowledge base for relevant articles.

        Args:
            query: Natural language question.
            top_k: Max results to return.

        Returns:
            List of dicts with id, title, content, score.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def get_article(article_id: str) -> dict[str, Any]:
        """Retrieve a single KB article by ID.

        Args:
            article_id: Article identifier.

        Returns:
            Article with id, title, content, metadata.
        """
        raise NotImplementedError("TODO")
