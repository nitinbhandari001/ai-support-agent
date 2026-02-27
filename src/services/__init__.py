"""ServiceContainer — wires all services together."""
from __future__ import annotations
import structlog
from src.config import Settings
from src.services.ai import AIService
from src.services.pinecone_store import build_store, PineconeStore
from src.services.retriever import KnowledgeRetriever
from src.services.responder import SupportResponder
from src.services.slack import SlackNotifier
from src.services.ticket_store import TicketStore

log = structlog.get_logger(__name__)


class ServiceContainer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.ai = AIService.from_settings(settings)
        self.store = build_store(settings)
        self.retriever = KnowledgeRetriever(
            self.store,
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap,
        )
        self.responder = SupportResponder(self.ai, settings.confidence_threshold)
        self.slack = SlackNotifier(settings.slack_bot_token, settings.slack_channel_escalations)
        self.tickets = TicketStore()

    async def startup(self) -> None:
        """Initialize async resources (Pinecone index)."""
        if isinstance(self.store, PineconeStore):
            try:
                await self.store.ensure_index()
            except Exception as exc:
                log.warning("pinecone_startup_failed", error=str(exc))
