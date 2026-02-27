"""MCP tools for customer context lookup."""
from __future__ import annotations
import structlog
from src.models import CustomerContext

log = structlog.get_logger(__name__)

# Mock customer store for demo
_CUSTOMERS: dict[str, CustomerContext] = {
    "cust_001": CustomerContext(customer_id="cust_001", name="Alice Johnson", email="alice@acme.com",
        plan="pro", account_age_days=365, open_tickets=1, recent_issues=["sync delay", "API auth"]),
    "cust_002": CustomerContext(customer_id="cust_002", name="Bob Smith", email="bob@startup.io",
        plan="starter", account_age_days=45, open_tickets=0, recent_issues=[]),
    "cust_003": CustomerContext(customer_id="cust_003", name="Carol Davis", email="carol@enterprise.com",
        plan="enterprise", account_age_days=720, open_tickets=2, recent_issues=["billing", "SSO"]),
    "cust_004": CustomerContext(customer_id="cust_004", name="Dan Lee", email="dan@freelance.dev",
        plan="free", account_age_days=12, open_tickets=0, recent_issues=[]),
}
_BY_EMAIL = {c.email: c for c in _CUSTOMERS.values()}


def register_customer_tools(mcp, container):
    """Register customer tools on the MCP server."""

    @mcp.tool
    async def get_customer_context(customer_id: str) -> str:
        """Look up customer details including plan, account age, and recent issues.

        Args:
            customer_id: Customer ID (e.g. cust_001) or email address.
        """
        customer = _CUSTOMERS.get(customer_id) or _BY_EMAIL.get(customer_id)
        if not customer:
            return f"Customer '{customer_id}' not found."
        return (
            f"Customer: {customer.name} ({customer.email})\n"
            f"Plan: {customer.plan} | Account age: {customer.account_age_days} days\n"
            f"Open tickets: {customer.open_tickets}\n"
            f"Recent issues: {', '.join(customer.recent_issues) or 'none'}"
        )

    @mcp.tool
    async def search_customers(query: str) -> str:
        """Search for customers by name or email address.

        Args:
            query: Name or email to search for.
        """
        q = query.lower()
        matches = [
            c for c in _CUSTOMERS.values()
            if q in c.name.lower() or q in c.email.lower()
        ]
        if not matches:
            return f"No customers found matching '{query}'."
        lines = [f"- {c.name} ({c.email}) — {c.plan} plan [ID: {c.customer_id}]" for c in matches]
        return f"Found {len(matches)} customer(s):\n" + "\n".join(lines)
