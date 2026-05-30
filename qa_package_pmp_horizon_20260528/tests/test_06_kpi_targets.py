"""
test_06_kpi_targets.py — KPI Targets CRUD
"""
import pytest
from httpx import AsyncClient


@pytest.mark.crud
async def test_list_kpi_targets(admin_client: AsyncClient):
    resp = await admin_client.get("/api/v1/kpi/targets")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data


@pytest.mark.crud
async def test_create_kpi_target(admin_client: AsyncClient, shared):
    """Buat target KPI untuk indikator yang sudah ada."""
    ind_id = shared.get("kpi_indicator_id")
    if not ind_id:
        pytest.skip("kpi_indicator_id not set")

    resp = await admin_client.post(
        "/api/v1/kpi/targets",
        json={
            "indicator_id": ind_id,
            "period": "quarterly",
            "period_year": 2026,
            "period_number": 1,
            "target_value": 95.0,
            "minimum_value": 80.0,
            "stretch_value": 100.0,
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["indicator_id"] == ind_id
    assert float(data["target_value"]) == 95.0
    assert data["period"] == "quarterly"
    assert data["period_year"] == 2026
    shared["kpi_target_id"] = data["id"]


@pytest.mark.crud
async def test_create_kpi_target_with_division(admin_client: AsyncClient, shared):
    """Target KPI bisa dikaitkan ke divisi tertentu."""
    ind_id = shared.get("kpi_indicator_id")
    div_id = shared.get("division_id")
    if not ind_id or not div_id:
        pytest.skip("kpi_indicator_id or division_id not set")

    resp = await admin_client.post(
        "/api/v1/kpi/targets",
        json={
            "indicator_id": ind_id,
            "division_id": div_id,
            "period": "quarterly",
            "period_year": 2026,
            "period_number": 2,
            "target_value": 90.0,
        },
    )
    assert resp.status_code == 201
    assert resp.json()["division_id"] == div_id


@pytest.mark.crud
async def test_create_kpi_target_invalid_period_number(admin_client: AsyncClient, shared):
    """period_number di luar range → 422."""
    ind_id = shared.get("kpi_indicator_id", "00000000-0000-0000-0000-000000000000")
    resp = await admin_client.post(
        "/api/v1/kpi/targets",
        json={
            "indicator_id": ind_id,
            "period": "monthly",
            "period_year": 2026,
            "period_number": 13,  # monthly max 12
            "target_value": 90.0,
        },
    )
    assert resp.status_code == 422


@pytest.mark.rbac
async def test_create_kpi_target_as_employee_forbidden(employee_client: AsyncClient, shared):
    """Employee tidak bisa buat target → 403."""
    ind_id = shared.get("kpi_indicator_id", "00000000-0000-0000-0000-000000000000")
    resp = await employee_client.post(
        "/api/v1/kpi/targets",
        json={
            "indicator_id": ind_id,
            "period": "quarterly",
            "period_year": 2026,
            "period_number": 1,
            "target_value": 90.0,
        },
    )
    assert resp.status_code == 403


@pytest.mark.crud
async def test_update_kpi_target(admin_client: AsyncClient, shared):
    """PATCH /kpi/targets/{id} → update target value."""
    target_id = shared.get("kpi_target_id")
    if not target_id:
        pytest.skip("kpi_target_id not set")

    resp = await admin_client.patch(
        f"/api/v1/kpi/targets/{target_id}",
        json={"target_value": 97.5},
    )
    assert resp.status_code == 200
    assert float(resp.json()["target_value"]) == 97.5


@pytest.mark.crud
async def test_delete_kpi_target(admin_client: AsyncClient, shared):
    """DELETE /kpi/targets/{id} → 204."""
    ind_id = shared.get("kpi_indicator_id")
    if not ind_id:
        pytest.skip()

    create_resp = await admin_client.post(
        "/api/v1/kpi/targets",
        json={
            "indicator_id": ind_id,
            "period": "annual",
            "period_year": 2025,
            "period_number": 1,
            "target_value": 85.0,
        },
    )
    assert create_resp.status_code == 201
    del_id = create_resp.json()["id"]

    del_resp = await admin_client.delete(f"/api/v1/kpi/targets/{del_id}")
    assert del_resp.status_code == 204
