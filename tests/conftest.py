"""Shared pytest fixtures."""
import pytest
from unittest.mock import MagicMock
from src.config import Config


@pytest.fixture
def config() -> Config:
    """Return test Config with dummy values."""
    return Config(
        anthropic_api_key="test-key",
        pinecone_api_key="test-pinecone",
        pinecone_environment="us-east-1-aws",
        pinecone_index_name="test-index",
        slack_bot_token="xoxb-test",
        slack_channel_support="#test",
        database_url="postgresql://dev:dev@localhost/test",
    )


@pytest.fixture
def mock_pinecone():
    return MagicMock()


@pytest.fixture
def mock_slack():
    return MagicMock()
