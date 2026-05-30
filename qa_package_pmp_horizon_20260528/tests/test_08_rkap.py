"""
test_08_rkap.py — RKAP CRUD + Items + RBAC
"""
import pytest
from httpx import AsyncClient


# ── RKAP ─────────────────────────────────────────────────────────────────────

@pytest.mark.smoke
@pytest.mark.crud
async def test_list_rkap(admin_client: AsyncClient):
    resp = await admin_client.get("/api/v1/rkap")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.crud
async def test_create_rkap_as_admin(admin_client: AsyncClient, shared):
    """Admin membuat RKAP baru."""
    resp = await admin_client.post(
        "/api/v1/rkap",
        json={
            "year": 2026,
            "title": "RKAP PT Pindad 2026 — QA Test",
            "description": "RKAP untuk keperluan QA testing",
            "total_budget": 2400000000000,  # 2.4 Triliun
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["year"] == 2026
    assert data["title"] == "RKAP PT Pindad 2026 — QA Test"
    assert data["status"] == "pending"
    assert data["item_count"] == 0
    shared["rkap_id"] = data["id"]


@pytest.mark.crud
async def test_create_rkap_as_manager(manager_client: AsyncClient):
    """Manager bisa membuat RKAP."""
    resp = await manager_client.post(
        "/api/v1/rkap",
        json={
            "year": 2025,
            "title": "RKAP 2025 — Manager QA",
            "total_budget": 100000000,
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_create_rkap_as_employee_forbidden(employee_client: AsyncClient):
    """Employee tidak bisa buat RKAP → 403."""
    resp = await employee_client.post(
        "/api/v1/rkap",
        json={"year": 2024, "title": "Forbidden RKAP", "total_budget": 0},
    )
    assert resp.status_code == 403


@pytest.mark.crud
async def test_get_rkap_by_id(admin_client: AsyncClient, shared):
    rkap_id = shared.get("rkap_id")
    if not rkap_id:
        pytest.skip()

    resp = await admin_client.get(f"/api/v1/rkap/{rkap_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == rkap_id


@pytest.mark.crud
async def test_update_rkap_title(admin_client: AsyncClient, shared):
    rkap_id = shared.get("rkap_id")
    if not rkap_id:
        pytest.skip()

    resp = await admin_client.patch(
        f"/api/v1/rkap/{rkap_id}",
        json={"title": "RKAP PT Pindad 2026 — Updated QA"},
    )
    assert resp.status_code == 200
    assert "Updated QA" in resp.json()["title"]


@pytest.mark.crud
async def test_update_rkap_status_to_approved(admin_client: AsyncClient, shared):
    """Admin mengubah status RKAP ke approved."""
    rkap_id = shared.get("rkap_id")
    if not rkap_id:
        pytest.skip()

    resp = await admin_client.patch(
        f"/api/v1/rkap/{rkap_id}",
        json={"status": "approved"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "approved"


# ── RKAP Items ────────────────────────────────────────────────────────────────

@pytest.mark.crud
async def test_list_rkap_items(admin_client: AsyncClient, shared):
    rkap_id = shared.get("rkap_id")
    if not rkap_id:
        pytest.skip()

    resp = await admin_client.get(f"/api/v1/rkap/{rkap_id}/items")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data


@pytest.mark.crud
async def test_create_rkap_item(admin_client: AsyncClient, shared):
    """Tambah item anggaran ke RKAP."""
    rkap_id = shared.get("rkap_id")
    div_id = shared.get("division_id") or shared.get("_division_id")
    if not rkap_id or not div_id:
        pytest.skip("rkap_id or division_id not set")

    # Reset status ke pending supaya bisa tambah item
    await admin_client.patch(f"/api/v1/rkap/{rkap_id}", json={"status": "pending"})

    resp = await admin_client.post(
        f"/api/v1/rkap/{rkap_id}/items",
        json={
            "division_id": div_id,
            "activity_name": "Pengadaan Peralatan Produksi QA",
            "budget_planned": 500000000,
            "budget_realized": 0,
            "q1_target": 125000000,
            "q2_target": 125000000,
            "q3_target": 125000000,
            "q4_target": 125000000,
            "notes": "Item anggaran QA testing",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["activity_name"] == "Pengadaan Peralatan Produksi QA"
    assert float(data["budget_planned"]) == 500000000
    assert float(data["absorption_pct"]) == 0  # belum ada realisasi
    shared["rkap_item_id"] = data["id"]


@pytest.mark.crud
async def test_rkap_item_count_increases(admin_client: AsyncClient, shared):
    """item_count di RKAP bertambah setelah tambah item."""
    rkap_id = shared.get("rkap_id")
    if not rkap_id:
        pytest.skip()

    resp = await admin_client.get(f"/api/v1/rkap/{rkap_id}")
    assert resp.json()["item_count"] >= 1


@pytest.mark.crud
async def test_update_rkap_item_realized(admin_client: AsyncClient, shared):
    """Update budget_realized → absorption_pct berubah."""
    rkap_id = shared.get("rkap_id")
    item_id = shared.get("rkap_item_id")
    if not rkap_id or not item_id:
        pytest.skip()

    resp = await admin_client.patch(
        f"/api/v1/rkap/{rkap_id}/items/{item_id}",
        json={"budget_realized": 250000000},
    )
    assert resp.status_code == 200
    data = resp.json()
    # absorption_pct = 250M / 500M = 50%
    assert float(data["absorption_pct"]) == pytest.approx(50.0, abs=0.1)


@pytest.mark.crud
async def test_delete_rkap_item(admin_client: AsyncClient, shared):
    """DELETE /rkap/{id}/items/{item_id} → 204."""
    rkap_id = shared.get("rkap_id")
    div_id = shared.get("division_id") or shared.get("_division_id")
    if not rkap_id or not div_id:
        pytest.skip()

    create_resp = await admin_client.post(
        f"/api/v1/rkap/{rkap_id}/items",
        json={
            "division_id": div_id,
            "activity_name": "Item Akan Dihapus",
            "budget_planned": 10000000,
        },
    )
    assert create_resp.status_code == 201
    del_item_id = create_resp.json()["id"]

    del_resp = await admin_client.delete(f"/api/v1/rkap/{rkap_id}/items/{del_item_id}")
    assert del_resp.status_code == 204


@pytest.mark.rbac
async def test_create_rkap_item_as_viewer_forbidden(viewer_client: AsyncClient, shared):
    """Viewer tidak bisa tambah item RKAP → 403."""
    rkap_id = shared.get("rkap_id", "00000000-0000-0000-0000-000000000000")
    div_id = shared.get("division_id", "00000000-0000-0000-0000-000000000000")
    resp = await viewer_client.post(
        f"/api/v1/rkap/{rkap_id}/items",
        json={"division_id": div_id, "activity_name": "Forbidden", "budget_planned": 100},
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_delete_rkap_as_manager_forbidden(manager_client: AsyncClient, shared):
    """Manager tidak bisa hapus RKAP → 403."""
    rkap_id = shared.get("rkap_id")
    if not rkap_id:
        pytest.skip()

    resp = await manager_client.delete(f"/api/v1/rkap/{rkap_id}")
    assert resp.status_code == 403


@pytest.mark.crud
async def test_rkap_response_shape(admin_client: AsyncClient, shared):
    """RKAP response memiliki field wajib."""
    rkap_id = shared.get("rkap_id")
    if not rkap_id:
        pytest.skip()

    resp = await admin_client.get(f"/api/v1/rkap/{rkap_id}")
    data = resp.json()
    required = ["id", "year", "title", "status", "total_budget",
                "item_count", "created_at", "updated_at"]
    for f in required:
        assert f in data, f"Field '{f}' missing from RKAP response"
