"""MCP tools for knowledge base search and article listing."""
from __future__ import annotations
import pathlib
from typing import Optional
import structlog

log = structlog.get_logger(__name__)


def format_results(results) -> str:
    if not results:
        return "No relevant articles found."
    lines = []
    for i, r in enumerate(results, 1):
        lines.append(
            f"{i}. [{r.category.upper()}] {r.title} (score: {r.score:.2f})\n"
            f"   {r.content[:300].strip()}..."
        )
    return "\n\n".join(lines)


def register_knowledge_tools(mcp, container):
    """Register knowledge base tools on the MCP server."""

    @mcp.tool
    async def search_knowledge_base(
        query: str,
        category: Optional[str] = None,
        top_k: int = 5,
    ) -> str:
        """Search the support knowledge base for articles relevant to a customer question.

        Returns the most relevant articles with content previews and relevance scores.

        Args:
            query: Natural language question or search terms.
            category: Optional filter — billing, account, integrations, troubleshooting, product.
            top_k: Maximum number of results to return (default 5).
        """
        try:
            result = await container.retriever.retrieve(query, top_k=top_k, category=category)
            return format_results(result.results)
        except Exception as exc:
            log.error("search_kb_error", error=str(exc))
            return f"Search failed: {exc}"

    @mcp.tool
    async def list_articles(category: Optional[str] = None) -> str:
        """List all available knowledge base articles, optionally filtered by category.

        Args:
            category: Optional category filter — billing, account, integrations, troubleshooting, product.
        """
        kb_path = pathlib.Path(container.settings.kb_path)
        if not kb_path.exists():
            return "Knowledge base not found."
        articles = []
        for md_file in sorted(kb_path.rglob("*.md")):
            cat = md_file.parent.name
            if cat == "knowledge_base":
                continue
            if category and cat != category:
                continue
            title = md_file.stem.replace("-", " ").title()
            for line in md_file.read_text(encoding="utf-8").splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            articles.append(f"- [{cat}] {title} ({md_file.stem})")
        if not articles:
            return f"No articles found{f' in category {category!r}' if category else ''}."
        return f"Knowledge base articles ({len(articles)} total):\n" + "\n".join(articles)
