"""
test_00_health.py — Health check & API reachability
Scope: smoke
"""
import pytest
from httpx import AsyncClient


@pytest.mark.smoke
async def test_health_endpoint_returns_200(client: AsyncClient):
    """GET /health → 200 OK dengan status: ok."""
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "app" in data
    assert "version" in data


@pytest.mark.smoke
async def test_docs_reachable(client: AsyncClient):
    """GET /docs → 200 OK (OpenAPI docs tersedia)."""
    resp = await client.get("/docs")
    assert resp.status_code == 200


@pytest.mark.smoke
async def test_openapi_json_valid(client: AsyncClient):
    """GET /openapi.json → valid OpenAPI schema dengan semua router terdaftar."""
    resp = await client.get("/openapi.json")
    assert resp.status_code == 200
    schema = resp.json()
    paths = schema.get("paths", {})

    # Pastikan semua endpoint utama terdaftar
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/auth/me" in paths
    assert "/api/v1/users" in paths
    assert "/api/v1/divisions" in paths
    assert "/api/v1/positions" in paths
    assert "/api/v1/kpi/indicators" in paths
    assert "/api/v1/kpi/targets" in paths
    assert "/api/v1/work-cards" in paths
    assert "/api/v1/rkap" in paths


@pytest.mark.smoke
async def test_unauthenticated_protected_route_returns_401(client: AsyncClient):
    """Request ke endpoint protected tanpa token → 401."""
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


@pytest.mark.smoke
async def test_invalid_route_returns_404(client: AsyncClient):
    """Request ke route tidak ada → 404."""
    resp = await client.get("/api/v1/tidak-ada-endpoint-ini")
    assert resp.status_code == 404
