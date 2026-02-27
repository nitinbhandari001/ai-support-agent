"""Domain exceptions for ai-support-agent."""


class SupportAgentError(Exception):
    """Base exception."""


class KnowledgeBaseError(SupportAgentError):
    pass


class ArticleNotFoundError(KnowledgeBaseError):
    pass


class EmbeddingError(SupportAgentError):
    pass


class RetrievalError(SupportAgentError):
    pass


class TicketNotFoundError(SupportAgentError):
    pass


class EscalationError(SupportAgentError):
    pass


class PineconeConnectionError(SupportAgentError):
    pass
