"""Tests for FastAPI routes using the test client."""

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from backend.main import app, lifespan


@pytest_asyncio.fixture
async def client():
    # Manually trigger lifespan so schema gets populated
    async with lifespan(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_schema_endpoint(client):
    resp = await client.get("/api/schema")
    assert resp.status_code == 200
    data = resp.json()
    assert "tables" in data
    assert "relationships" in data
    table_names = [t["name"] for t in data["tables"]]
    assert "customers" in table_names
    assert "orders" in table_names
    assert "products" in table_names


@pytest.mark.asyncio
async def test_export_empty_session(client):
    resp = await client.get("/api/export?session_id=nonexistent")
    assert resp.status_code == 200
    assert "No results" in resp.text


@pytest.mark.asyncio
async def test_ask_missing_question(client):
    resp = await client.post("/api/ask", json={"question": ""})
    assert resp.status_code == 422  # Pydantic validation error
