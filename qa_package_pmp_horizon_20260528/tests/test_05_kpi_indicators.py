"""
test_05_kpi_indicators.py — KPI Indicators CRUD + RBAC
"""
import pytest
from httpx import AsyncClient


@pytest.mark.smoke
@pytest.mark.crud
async def test_list_kpi_indicators(admin_client: AsyncClient):
    """GET /kpi/indicators → 200."""
    resp = await admin_client.get("/api/v1/kpi/indicators")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.crud
async def test_create_kpi_indicator_as_admin(admin_client: AsyncClient, shared):
    """Admin membuat indikator KPI baru."""
    resp = await admin_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-QA-001",
            "name": "On-Time Delivery Rate QA",
            "description": "Persentase pengiriman tepat waktu",
            "category": "financial",
            "kpi_type": "quantitative",
            "unit": "%",
            "weight": 20,
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["code"] == "KPI-QA-001"
    assert data["weight"] == "20"  # Decimal dikembalikan sebagai string
    assert data["is_active"] is True
    shared["kpi_indicator_id"] = data["id"]


@pytest.mark.crud
async def test_create_kpi_indicator_as_manager(manager_client: AsyncClient):
    """Manager juga bisa membuat indikator KPI."""
    resp = await manager_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-QA-MGR-001",
            "name": "Manager KPI Indicator",
            "category": "internal_process",
            "kpi_type": "quantitative",
            "weight": 10,
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_create_kpi_indicator_as_employee_forbidden(employee_client: AsyncClient):
    """Employee tidak bisa membuat indikator → 403."""
    resp = await employee_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-QA-EMP",
            "name": "Forbidden KPI",
            "category": "financial",
            "kpi_type": "quantitative",
            "weight": 10,
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_create_kpi_indicator_as_viewer_forbidden(viewer_client: AsyncClient):
    """Viewer tidak bisa membuat indikator → 403."""
    resp = await viewer_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-VW",
            "name": "Viewer Forbidden",
            "category": "customer",
            "kpi_type": "qualitative",
            "weight": 5,
        },
    )
    assert resp.status_code == 403


@pytest.mark.crud
async def test_create_kpi_indicator_duplicate_code(admin_client: AsyncClient):
    """Kode duplikat → 409."""
    resp = await admin_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-QA-001",  # sudah ada
            "name": "Duplikat",
            "category": "financial",
            "kpi_type": "quantitative",
            "weight": 10,
        },
    )
    assert resp.status_code in (409, 400)


@pytest.mark.crud
async def test_get_kpi_indicator_by_id(admin_client: AsyncClient, shared):
    """GET /kpi/indicators/{id} → detail indikator."""
    ind_id = shared.get("kpi_indicator_id")
    if not ind_id:
        pytest.skip("kpi_indicator_id not set")

    resp = await admin_client.get(f"/api/v1/kpi/indicators/{ind_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == ind_id
    assert data["code"] == "KPI-QA-001"


@pytest.mark.crud
async def test_update_kpi_indicator(admin_client: AsyncClient, shared):
    """PATCH /kpi/indicators/{id} → update berhasil."""
    ind_id = shared.get("kpi_indicator_id")
    if not ind_id:
        pytest.skip("kpi_indicator_id not set")

    resp = await admin_client.patch(
        f"/api/v1/kpi/indicators/{ind_id}",
        json={"weight": 25, "description": "Updated by QA"},
    )
    assert resp.status_code == 200
    assert resp.json()["weight"] == "25"


@pytest.mark.rbac
async def test_delete_kpi_indicator_as_manager_forbidden(manager_client: AsyncClient, shared):
    """Manager tidak bisa hapus indikator → 403."""
    ind_id = shared.get("kpi_indicator_id")
    if not ind_id:
        pytest.skip("kpi_indicator_id not set")

    resp = await manager_client.delete(f"/api/v1/kpi/indicators/{ind_id}")
    assert resp.status_code == 403


@pytest.mark.crud
async def test_delete_kpi_indicator_as_admin(admin_client: AsyncClient):
    """Admin bisa hapus indikator → 204."""
    create_resp = await admin_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-DEL-QA",
            "name": "KPI Akan Dihapus",
            "category": "learning_growth",
            "kpi_type": "qualitative",
            "weight": 5,
        },
    )
    assert create_resp.status_code == 201
    del_id = create_resp.json()["id"]

    del_resp = await admin_client.delete(f"/api/v1/kpi/indicators/{del_id}")
    assert del_resp.status_code == 204


@pytest.mark.crud
async def test_kpi_indicator_response_shape(admin_client: AsyncClient, shared):
    """KPI indicator response memiliki field wajib."""
    ind_id = shared.get("kpi_indicator_id")
    if not ind_id:
        pytest.skip()

    resp = await admin_client.get(f"/api/v1/kpi/indicators/{ind_id}")
    data = resp.json()
    required = ["id", "code", "name", "category", "kpi_type", "weight", "is_active",
                "created_at", "updated_at"]
    for f in required:
        assert f in data, f"Field '{f}' missing"


@pytest.mark.crud
async def test_kpi_indicator_weight_validation(admin_client: AsyncClient):
    """Weight di luar 0–100 → 422."""
    resp = await admin_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-INVALID-W",
            "name": "Invalid Weight",
            "category": "financial",
            "kpi_type": "quantitative",
            "weight": 150,  # > 100
        },
    )
    assert resp.status_code == 422
