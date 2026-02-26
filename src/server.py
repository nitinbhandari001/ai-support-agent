"""FastMCP + FastAPI server entry point."""
from mcp.server.fastmcp import FastMCP
from fastapi import FastAPI
from .config import Config
from .tools import knowledge, customer, tickets, escalation

mcp = FastMCP("ai-support-agent")
app = FastAPI(title="AI Support Agent")

knowledge.register(mcp)
customer.register(mcp)
tickets.register(mcp)
escalation.register(mcp)


def main() -> None:
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
