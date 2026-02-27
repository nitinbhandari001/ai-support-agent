"""Optional FastAPI HTTP wrapper for testing and demo without MCP client."""
from __future__ import annotations
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from src.config import get_settings, configure_logging
from src.services import ServiceContainer
from src.models import SupportResponse, TicketStatus, TicketPriority
import uuid


class AskRequest(BaseModel):
    question: str
    customer_id: Optional[str] = None


class CreateTicketRequest(BaseModel):
    customer_id: str
    subject: str
    description: str
    priority: str = "medium"


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    container = ServiceContainer(settings)
    await container.startup()
    app.state.container = container
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="AI Support Agent",
        version="0.1.0",
        description="RAG-powered customer support with Pinecone + multi-provider AI",
        lifespan=lifespan,
    )
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

    @app.get("/api/health")
    async def health(request: Request):
        svc = request.app.state.container
        pinecone_ok = False
        try:
            from src.services.pinecone_store import PineconeStore
            if isinstance(svc.store, PineconeStore):
                stats = await svc.store.get_stats()
                pinecone_ok = True
            else:
                pinecone_ok = False  # using local TF-IDF
        except Exception:
            pass
        return {
            "status": "ok",
            "version": "0.1.0",
            "tickets": await svc.tickets.count(),
            "pinecone_connected": pinecone_ok,
            "ai_providers": len(svc.ai._providers),
        }

    @app.post("/api/support/ask", response_model=SupportResponse)
    async def ask(body: AskRequest, request: Request):
        svc = request.app.state.container
        retrieval = await svc.retriever.retrieve(body.question, top_k=svc.settings.top_k_results)
        from src.tools.customer import _CUSTOMERS, _BY_EMAIL
        customer = _CUSTOMERS.get(body.customer_id or "") or _BY_EMAIL.get(body.customer_id or "")
        return await svc.responder.generate_response(body.question, retrieval.results, customer)

    @app.get("/api/support/search")
    async def search(q: str, request: Request, category: Optional[str] = None):
        svc = request.app.state.container
        result = await svc.retriever.retrieve(q, top_k=5, category=category)
        return {"query": q, "results": [r.model_dump() for r in result.results]}

    @app.post("/api/tickets", status_code=201)
    async def create_ticket(body: CreateTicketRequest, request: Request):
        from src.models import Ticket
        svc = request.app.state.container
        try:
            prio = TicketPriority(body.priority)
        except ValueError:
            prio = TicketPriority.medium
        ticket = Ticket(
            id=f"TKT-{uuid.uuid4().hex[:6].upper()}",
            customer_id=body.customer_id,
            subject=body.subject,
            description=body.description,
            priority=prio,
        )
        return (await svc.tickets.create(ticket)).model_dump()

    @app.get("/api/tickets")
    async def list_tickets(request: Request, status: Optional[str] = None, limit: int = 20):
        svc = request.app.state.container
        filter_status = TicketStatus(status) if status else None
        tickets = await svc.tickets.list_all(status=filter_status, limit=limit)
        return [t.model_dump() for t in tickets]

    @app.get("/api/tickets/{ticket_id}")
    async def get_ticket(ticket_id: str, request: Request):
        svc = request.app.state.container
        ticket = await svc.tickets.get(ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
        return ticket.model_dump()

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run("src.api.app:app", host="0.0.0.0", port=settings.fastapi_port, reload=True)
