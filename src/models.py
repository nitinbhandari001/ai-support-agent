"""Pydantic v2 models for the support agent pipeline."""
from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class KBArticle(BaseModel):
    """Knowledge base article metadata."""
    id: str
    title: str
    category: str
    content: str
    chunk_index: Optional[int] = None
    total_chunks: Optional[int] = None


class KBChunk(BaseModel):
    """A chunk of a KB article ready for embedding."""
    id: str                      # "billing/pricing-plans#chunk-0"
    article_id: str
    title: str
    category: str
    content: str
    chunk_index: int
    metadata: dict = Field(default_factory=dict)


class SearchResult(BaseModel):
    """Single search result from vector store."""
    chunk_id: str
    article_id: str
    title: str
    category: str
    content: str
    score: float


class RetrievalResult(BaseModel):
    """Complete retrieval result with ranked chunks."""
    query: str
    results: list[SearchResult]
    total_found: int


class CustomerContext(BaseModel):
    """Customer data for personalised responses."""
    customer_id: str
    name: str
    email: str
    plan: str                    # free, starter, pro, enterprise
    account_age_days: int
    open_tickets: int
    recent_issues: list[str] = Field(default_factory=list)


class TicketStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    waiting_on_customer = "waiting_on_customer"
    escalated = "escalated"
    resolved = "resolved"
    closed = "closed"


class TicketPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


class Ticket(BaseModel):
    """Support ticket."""
    id: str
    customer_id: str
    subject: str
    description: str
    status: TicketStatus = TicketStatus.open
    priority: TicketPriority = TicketPriority.medium
    category: Optional[str] = None
    assigned_to: Optional[str] = None
    ai_response: Optional[str] = None
    ai_confidence: Optional[float] = None
    ai_sources: list[str] = Field(default_factory=list)
    escalation_reason: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None


class SupportResponse(BaseModel):
    """AI-generated support response."""
    answer: str
    confidence: float            # 0.0 – 1.0
    sources: list[str] = Field(default_factory=list)
    suggested_actions: list[str] = Field(default_factory=list)
    should_escalate: bool = False
    escalation_reason: Optional[str] = None
