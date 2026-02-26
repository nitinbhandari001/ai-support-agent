"""Configuration from environment variables."""
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    """App configuration."""

    anthropic_api_key: str
    pinecone_api_key: str
    pinecone_environment: str
    pinecone_index_name: str
    slack_bot_token: str
    slack_channel_support: str
    database_url: str
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Config":
        """Load config from environment."""
        return cls(
            anthropic_api_key=os.environ["ANTHROPIC_API_KEY"],
            pinecone_api_key=os.environ["PINECONE_API_KEY"],
            pinecone_environment=os.getenv("PINECONE_ENVIRONMENT", "us-east-1-aws"),
            pinecone_index_name=os.getenv("PINECONE_INDEX_NAME", "support-knowledge"),
            slack_bot_token=os.environ["SLACK_BOT_TOKEN"],
            slack_channel_support=os.getenv("SLACK_CHANNEL_SUPPORT", "#support"),
            database_url=os.environ["DATABASE_URL"],
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
