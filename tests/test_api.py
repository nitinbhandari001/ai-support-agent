"""Integration tests for the FastAPI endpoints."""
from __future__ import annotations
import pytest


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_health_returns_ok(async_client):
    resp = await async_client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "tickets" in data


# ---------------------------------------------------------------------------
# POST /api/support/ask
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ask_returns_200(async_client):
    resp = await async_client.post(
        "/api/support/ask",
        json={"question": "How do I reset my password?"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "answer" in data
    assert "confidence" in data
    assert isinstance(data["should_escalate"], bool)


@pytest.mark.asyncio
async def test_ask_with_customer_id(async_client):
    """Known customer_id should not cause 500."""
    resp = await async_client.post(
        "/api/support/ask",
        json={"question": "I want a refund", "customer_id": "cust_001"},
    )
    assert resp.status_code == 200
    data = resp.json()
    # "refund" is an escalation keyword → should_escalate True
    assert data["should_escalate"] is True


# ---------------------------------------------------------------------------
# GET /api/support/search
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_search_returns_results(async_client):
    resp = await async_client.get("/api/support/search", params={"q": "pricing plans"})
    assert resp.status_code == 200
    data = resp.json()
    assert "query" in data
    assert "results" in data
    assert isinstance(data["results"], list)


# ---------------------------------------------------------------------------
# Tickets CRUD
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_create_ticket_returns_201(async_client):
    resp = await async_client.post("/api/tickets", json={
        "customer_id": "cust_001",
        "subject": "Test ticket",
        "description": "Created by test suite",
        "priority": "high",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["subject"] == "Test ticket"
    assert data["priority"] == "high"
    assert "id" in data


@pytest.mark.asyncio
async def test_list_tickets(async_client):
    # Create one first
    await async_client.post("/api/tickets", json={
        "customer_id": "cust_002",
        "subject": "List test",
        "description": "desc",
    })
    resp = await async_client.get("/api/tickets")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_get_ticket_by_id(async_client):
    create_resp = await async_client.post("/api/tickets", json={
        "customer_id": "cust_001",
        "subject": "Fetch me",
        "description": "get by id test",
    })
    ticket_id = create_resp.json()["id"]
    get_resp = await async_client.get(f"/api/tickets/{ticket_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == ticket_id


@pytest.mark.asyncio
async def test_get_ticket_not_found(async_client):
    resp = await async_client.get("/api/tickets/TKT-DOESNOTEXIST")
    assert resp.status_code == 404
