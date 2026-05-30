"""
test_03_divisions.py — Division CRUD + RBAC
"""
import pytest
from httpx import AsyncClient


@pytest.mark.smoke
@pytest.mark.crud
async def test_list_divisions_authenticated(admin_client: AsyncClient):
    """GET /divisions → 200, paginated response."""
    resp = await admin_client.get("/api/v1/divisions")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert data["total"] >= 1  # minimal DIV-QA dari seed


@pytest.mark.crud
async def test_list_divisions_as_viewer(viewer_client: AsyncClient):
    """Viewer dapat melihat divisions."""
    resp = await viewer_client.get("/api/v1/divisions")
    assert resp.status_code == 200


@pytest.mark.crud
async def test_create_division_as_admin(admin_client: AsyncClient, shared):
    """Admin membuat divisi baru."""
    resp = await admin_client.post(
        "/api/v1/divisions",
        json={"name": "Divisi Produksi QA", "code": "DIV-PROD-QA", "description": "Test divisi produksi"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Divisi Produksi QA"
    assert data["code"] == "DIV-PROD-QA"
    shared["division_id"] = data["id"]


@pytest.mark.crud
async def test_create_division_with_parent(admin_client: AsyncClient, shared):
    """Buat sub-divisi dengan parent_id."""
    parent_id = shared.get("division_id")
    if not parent_id:
        pytest.skip("division_id not set")

    resp = await admin_client.post(
        "/api/v1/divisions",
        json={
            "name": "Sub Divisi QA",
            "code": "DIV-SUB-QA",
            "parent_id": parent_id,
        },
    )
    assert resp.status_code == 201
    assert resp.json()["parent_id"] == parent_id


@pytest.mark.crud
async def test_create_division_duplicate_code_returns_409(admin_client: AsyncClient):
    """Duplikasi kode divisi → 409."""
    resp = await admin_client.post(
        "/api/v1/divisions",
        json={"name": "Duplikat QA", "code": "DIV-QA"},  # DIV-QA sudah ada
    )
    assert resp.status_code in (409, 400)


@pytest.mark.rbac
async def test_create_division_as_employee_forbidden(employee_client: AsyncClient):
    """Employee tidak bisa membuat divisi → 403."""
    resp = await employee_client.post(
        "/api/v1/divisions",
        json={"name": "Forbidden Div", "code": "DIV-FB-01"},
    )
    assert resp.status_code == 403


@pytest.mark.crud
async def test_get_division_by_id(admin_client: AsyncClient, shared):
    """GET /divisions/{id} → detail divisi."""
    div_id = shared.get("division_id")
    if not div_id:
        pytest.skip("division_id not set")

    resp = await admin_client.get(f"/api/v1/divisions/{div_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == div_id


@pytest.mark.crud
async def test_update_division(admin_client: AsyncClient, shared):
    """PATCH /divisions/{id} → update berhasil."""
    div_id = shared.get("division_id")
    if not div_id:
        pytest.skip("division_id not set")

    resp = await admin_client.patch(
        f"/api/v1/divisions/{div_id}",
        json={"description": "Updated by QA test"},
    )
    assert resp.status_code == 200
    assert resp.json()["description"] == "Updated by QA test"


@pytest.mark.crud
async def test_delete_division(admin_client: AsyncClient, shared):
    """DELETE /divisions/{id} → 204 No Content."""
    # Buat divisi baru khusus untuk dihapus
    create_resp = await admin_client.post(
        "/api/v1/divisions",
        json={"name": "Divisi Akan Dihapus", "code": "DIV-DEL-QA"},
    )
    assert create_resp.status_code == 201
    del_id = create_resp.json()["id"]

    del_resp = await admin_client.delete(f"/api/v1/divisions/{del_id}")
    assert del_resp.status_code == 204

    # Verifikasi tidak ada lagi
    get_resp = await admin_client.get(f"/api/v1/divisions/{del_id}")
    assert get_resp.status_code == 404


@pytest.mark.rbac
async def test_delete_division_as_viewer_forbidden(viewer_client: AsyncClient, shared):
    """Viewer tidak bisa menghapus divisi → 403."""
    div_id = shared.get("division_id")
    if not div_id:
        pytest.skip("division_id not set")

    resp = await viewer_client.delete(f"/api/v1/divisions/{div_id}")
    assert resp.status_code == 403


@pytest.mark.crud
async def test_division_response_shape(admin_client: AsyncClient, shared):
    """Division response memiliki semua field wajib."""
    div_id = shared.get("division_id")
    if not div_id:
        pytest.skip("division_id not set")

    resp = await admin_client.get(f"/api/v1/divisions/{div_id}")
    data = resp.json()
    required = ["id", "name", "code", "description", "parent_id", "created_at", "updated_at"]
    for f in required:
        assert f in data, f"Field '{f}' missing"
