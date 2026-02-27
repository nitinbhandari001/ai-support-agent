"""FastMCP 3.0 MCP server entry point."""
from __future__ import annotations
from contextlib import asynccontextmanager
from fastmcp import FastMCP
import structlog
from src.config import get_settings, configure_logging
from src.services import ServiceContainer
from src.tools import register_all_tools

log = structlog.get_logger(__name__)

# Module-level container (set during lifespan)
_container: ServiceContainer | None = None


def get_container() -> ServiceContainer:
    if _container is None:
        raise RuntimeError("ServiceContainer not initialised")
    return _container


# Create MCP server
mcp = FastMCP(
    "AI Support Agent",
    instructions=(
        "You are a customer support assistant for FlowSync, a workflow automation platform. "
        "Use answer_question for support queries. Use search_knowledge_base for research. "
        "Create and manage tickets as needed. Escalate to human when confidence is low."
    ),
)


@asynccontextmanager
async def lifespan():
    global _container
    settings = get_settings()
    configure_logging(settings.log_level)
    _container = ServiceContainer(settings)
    await _container.startup()
    register_all_tools(mcp, _container)
    log.info("mcp_server_ready")
    yield
    log.info("mcp_server_shutdown")


if __name__ == "__main__":
    import asyncio

    async def _main():
        async with lifespan():
            mcp.run()

    asyncio.run(_main())
