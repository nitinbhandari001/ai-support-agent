"""App configuration loaded from environment variables."""
from __future__ import annotations
import os
import logging
from dataclasses import dataclass, field
from functools import lru_cache
from dotenv import load_dotenv
import structlog

load_dotenv()


@dataclass(frozen=True)
class Settings:
    # Pinecone
    pinecone_api_key: str = field(default_factory=lambda: os.getenv("PINECONE_API_KEY", ""))
    pinecone_index_name: str = field(default_factory=lambda: os.getenv("PINECONE_INDEX_NAME", "support-kb"))
    pinecone_cloud: str = field(default_factory=lambda: os.getenv("PINECONE_CLOUD", "aws"))
    pinecone_region: str = field(default_factory=lambda: os.getenv("PINECONE_REGION", "us-east-1"))
    pinecone_embed_model: str = field(default_factory=lambda: os.getenv("PINECONE_EMBED_MODEL", "multilingual-e5-large"))
    pinecone_embed_field: str = field(default_factory=lambda: os.getenv("PINECONE_EMBED_FIELD", "chunk_text"))
    # AI providers
    groq_api_key: str = field(default_factory=lambda: os.getenv("GROQ_API_KEY", ""))
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    openrouter_api_key: str = field(default_factory=lambda: os.getenv("OPENROUTER_API_KEY", ""))
    # Slack
    slack_bot_token: str = field(default_factory=lambda: os.getenv("SLACK_BOT_TOKEN", ""))
    slack_channel_escalations: str = field(default_factory=lambda: os.getenv("SLACK_CHANNEL_ESCALATIONS", "support-escalations"))
    # App
    confidence_threshold: float = field(default_factory=lambda: float(os.getenv("CONFIDENCE_THRESHOLD", "0.7")))
    top_k_results: int = field(default_factory=lambda: int(os.getenv("TOP_K_RESULTS", "5")))
    chunk_size: int = field(default_factory=lambda: int(os.getenv("CHUNK_SIZE", "500")))
    chunk_overlap: int = field(default_factory=lambda: int(os.getenv("CHUNK_OVERLAP", "100")))
    kb_path: str = field(default_factory=lambda: os.getenv("KB_PATH", "./knowledge_base"))
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    fastapi_port: int = field(default_factory=lambda: int(os.getenv("FASTAPI_PORT", "8002")))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def configure_logging(level: str = "INFO") -> None:
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, level.upper(), logging.INFO)
        ),
        processors=[
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(),
        ],
    )
