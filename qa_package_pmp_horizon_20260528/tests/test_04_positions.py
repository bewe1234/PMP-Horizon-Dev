"""
test_04_positions.py — Position CRUD + RBAC
"""
import pytest
from httpx import AsyncClient


@pytest.mark.crud
async def test_list_positions(admin_client: AsyncClient):
    resp = await admin_client.get("/api/v1/positions")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert data["total"] >= 1


@pytest.mark.crud
async def test_create_position(admin_client: AsyncClient, shared):
    """Admin membuat jabatan baru."""
    div_id = shared.get("division_id")
    if not div_id:
        pytest.skip("division_id not set — run test_03 first")

    resp = await admin_client.post(
        "/api/v1/positions",
        json={
            "title": "Senior QA Engineer",
            "code": "POS-SQA-01",
            "level": 6,
            "division_id": div_id,
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Senior QA Engineer"
    assert data["level"] == 6
    assert data["division_id"] == div_id
    shared["position_id"] = data["id"]


@pytest.mark.crud
async def test_create_position_invalid_level(admin_client: AsyncClient, shared):
    """Level di luar 1-10 → 422."""
    div_id = shared.get("division_id", "00000000-0000-0000-0000-000000000000")
    resp = await admin_client.post(
        "/api/v1/positions",
        json={
            "title": "Invalid Level",
            "code": "POS-INV",
            "level": 99,
            "division_id": div_id,
        },
    )
    assert resp.status_code == 422


@pytest.mark.rbac
async def test_create_position_as_employee_forbidden(employee_client: AsyncClient, shared):
    """Employee tidak bisa buat jabatan → 403."""
    div_id = shared.get("division_id", "00000000-0000-0000-0000-000000000000")
    resp = await employee_client.post(
        "/api/v1/positions",
        json={"title": "Forbidden", "code": "POS-FB", "level": 5, "division_id": div_id},
    )
    assert resp.status_code == 403


@pytest.mark.crud
async def test_update_position(admin_client: AsyncClient, shared):
    """PATCH /positions/{id} → jabatan terupdate."""
    pos_id = shared.get("position_id")
    if not pos_id:
        pytest.skip("position_id not set")

    resp = await admin_client.patch(
        f"/api/v1/positions/{pos_id}",
        json={"title": "Lead QA Engineer", "level": 7},
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Lead QA Engineer"
    assert resp.json()["level"] == 7


@pytest.mark.crud
async def test_delete_position(admin_client: AsyncClient, shared):
    """DELETE /positions/{id} → 204."""
    div_id = shared.get("division_id")
    if not div_id:
        pytest.skip("division_id not set")

    create_resp = await admin_client.post(
        "/api/v1/positions",
        json={"title": "Jabatan Dihapus", "code": "POS-DEL-QA", "level": 4, "division_id": div_id},
    )
    del_id = create_resp.json()["id"]

    del_resp = await admin_client.delete(f"/api/v1/positions/{del_id}")
    assert del_resp.status_code == 204


@pytest.mark.crud
async def test_position_response_shape(admin_client: AsyncClient, shared):
    pos_id = shared.get("position_id")
    if not pos_id:
        pytest.skip("position_id not set")

    resp = await admin_client.get(f"/api/v1/positions/{pos_id}") if hasattr(admin_client, "get") else None
    # Positions may not have a GET by ID, verify via list
    resp = await admin_client.get("/api/v1/positions?size=100")
    data = resp.json()
    pos = next((p for p in data["items"] if p["id"] == pos_id), None)
    if pos:
        required = ["id", "title", "code", "level", "division_id", "created_at", "updated_at"]
        for f in required:
            assert f in pos, f"Field '{f}' missing from position response"
