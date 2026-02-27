"""MCP tool registration."""
from src.tools.knowledge import register_knowledge_tools
from src.tools.customer import register_customer_tools
from src.tools.tickets import register_ticket_tools
from src.tools.support import register_support_tools


def register_all_tools(mcp, container) -> None:
    """Register all MCP tools."""
    register_knowledge_tools(mcp, container)
    register_customer_tools(mcp, container)
    register_ticket_tools(mcp, container)
    register_support_tools(mcp, container)
