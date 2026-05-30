"""
test_09_rbac.py — Comprehensive RBAC Matrix
Memverifikasi setiap kombinasi role × endpoint sesuai policy.

Policy Matrix:
  super_admin : akses penuh semua endpoint
  admin       : CRUD users, divisions, positions, KPI indicators, RKAP; READ work cards
  manager     : READ/WRITE work cards, READ KPI, buat RKAP; TIDAK bisa DELETE RKAP
  employee    : READ/buat sendiri work cards, TIDAK bisa master data
  viewer      : READ saja semua resource, TIDAK bisa create/update/delete apapun
"""
import pytest
from httpx import AsyncClient


# ─────────────────────────────────────────────────────────────────────────────
# Helper
# ─────────────────────────────────────────────────────────────────────────────

FAKE_UUID = "00000000-0000-0000-0000-000000000000"


# ─────────────────────────────────────────────────────────────────────────────
# 1. UNAUTHENTICATED — semua endpoint protected harus 401
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
async def test_unauth_get_users(client: AsyncClient):
    resp = await client.get("/api/v1/users")
    assert resp.status_code == 401


@pytest.mark.rbac
async def test_unauth_get_divisions(client: AsyncClient):
    resp = await client.get("/api/v1/divisions")
    assert resp.status_code == 401


@pytest.mark.rbac
async def test_unauth_get_work_cards(client: AsyncClient):
    resp = await client.get("/api/v1/work-cards")
    assert resp.status_code == 401


@pytest.mark.rbac
async def test_unauth_get_kpi_indicators(client: AsyncClient):
    resp = await client.get("/api/v1/kpi/indicators")
    assert resp.status_code == 401


@pytest.mark.rbac
async def test_unauth_get_rkap(client: AsyncClient):
    resp = await client.get("/api/v1/rkap")
    assert resp.status_code == 401


@pytest.mark.rbac
async def test_unauth_post_login_invalid(client: AsyncClient):
    """Login dengan kredensial salah tetap 401."""
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "nobody@pindad.co.id", "password": "wrong"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 401


# ─────────────────────────────────────────────────────────────────────────────
# 2. VIEWER — hanya bisa READ
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
async def test_viewer_can_list_work_cards(viewer_client: AsyncClient):
    resp = await viewer_client.get("/api/v1/work-cards")
    assert resp.status_code == 200


@pytest.mark.rbac
async def test_viewer_can_list_kpi_indicators(viewer_client: AsyncClient):
    resp = await viewer_client.get("/api/v1/kpi/indicators")
    assert resp.status_code == 200


@pytest.mark.rbac
async def test_viewer_can_list_rkap(viewer_client: AsyncClient):
    resp = await viewer_client.get("/api/v1/rkap")
    assert resp.status_code == 200


@pytest.mark.rbac
async def test_viewer_cannot_create_user(viewer_client: AsyncClient):
    resp = await viewer_client.post(
        "/api/v1/users",
        json={
            "email": "newuser@pindad.co.id",
            "full_name": "New User",
            "employee_id": "EMP999",
            "role": "employee",
            "password": "Pass1234!",
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_create_division(viewer_client: AsyncClient):
    resp = await viewer_client.post(
        "/api/v1/divisions",
        json={"name": "Divisi Viewer", "code": "VW-DIV"},
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_create_position(viewer_client: AsyncClient):
    resp = await viewer_client.post(
        "/api/v1/positions",
        json={"title": "Jabatan Viewer", "code": "VW-POS", "level": 1},
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_create_kpi_indicator(viewer_client: AsyncClient):
    resp = await viewer_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-VW-RBAC",
            "name": "Viewer Forbidden",
            "category": "financial",
            "kpi_type": "quantitative",
            "weight": 10,
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_create_kpi_target(viewer_client: AsyncClient):
    resp = await viewer_client.post(
        "/api/v1/kpi/targets",
        json={
            "indicator_id": FAKE_UUID,
            "period": "quarterly",
            "period_year": 2026,
            "period_number": 1,
            "target_value": 90.0,
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_create_rkap(viewer_client: AsyncClient):
    resp = await viewer_client.post(
        "/api/v1/rkap",
        json={"year": 2026, "title": "Viewer RKAP", "total_budget": 100},
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_create_rkap_item(viewer_client: AsyncClient, shared):
    rkap_id = shared.get("rkap_id", FAKE_UUID)
    resp = await viewer_client.post(
        f"/api/v1/rkap/{rkap_id}/items",
        json={
            "division_id": FAKE_UUID,
            "activity_name": "Viewer Item",
            "budget_planned": 100,
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_create_work_card(viewer_client: AsyncClient):
    from datetime import date, timedelta
    resp = await viewer_client.post(
        "/api/v1/work-cards",
        json={
            "title": "Viewer Work Card",
            "priority": "low",
            "planned_start": date.today().isoformat(),
            "planned_end": (date.today() + timedelta(days=3)).isoformat(),
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_update_work_card(viewer_client: AsyncClient, shared):
    wc_id = shared.get("work_card_id", FAKE_UUID)
    resp = await viewer_client.patch(
        f"/api/v1/work-cards/{wc_id}",
        json={"priority": "critical"},
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_delete_kpi_indicator(viewer_client: AsyncClient, shared):
    ind_id = shared.get("kpi_indicator_id", FAKE_UUID)
    resp = await viewer_client.delete(f"/api/v1/kpi/indicators/{ind_id}")
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_viewer_cannot_delete_rkap(viewer_client: AsyncClient, shared):
    rkap_id = shared.get("rkap_id", FAKE_UUID)
    resp = await viewer_client.delete(f"/api/v1/rkap/{rkap_id}")
    assert resp.status_code == 403


# ─────────────────────────────────────────────────────────────────────────────
# 3. EMPLOYEE — work cards sendiri + read
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
async def test_employee_can_list_work_cards(employee_client: AsyncClient):
    resp = await employee_client.get("/api/v1/work-cards")
    assert resp.status_code == 200


@pytest.mark.rbac
async def test_employee_can_create_work_card(employee_client: AsyncClient):
    from datetime import date, timedelta
    resp = await employee_client.post(
        "/api/v1/work-cards",
        json={
            "title": "RBAC Employee Work Card",
            "priority": "medium",
            "planned_start": date.today().isoformat(),
            "planned_end": (date.today() + timedelta(days=5)).isoformat(),
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_employee_cannot_create_user(employee_client: AsyncClient):
    resp = await employee_client.post(
        "/api/v1/users",
        json={
            "email": "emp_creates@pindad.co.id",
            "full_name": "Forbidden",
            "employee_id": "EMP998",
            "role": "employee",
            "password": "Pass1234!",
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_employee_cannot_create_division(employee_client: AsyncClient):
    resp = await employee_client.post(
        "/api/v1/divisions",
        json={"name": "Employee Div", "code": "EMP-DIV"},
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_employee_cannot_create_position(employee_client: AsyncClient):
    resp = await employee_client.post(
        "/api/v1/positions",
        json={"title": "Employee Pos", "code": "EMP-POS", "level": 1},
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_employee_cannot_create_kpi_indicator(employee_client: AsyncClient):
    resp = await employee_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-EMP-RBAC",
            "name": "Employee Indicator",
            "category": "financial",
            "kpi_type": "quantitative",
            "weight": 10,
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_employee_cannot_create_kpi_target(employee_client: AsyncClient, shared):
    ind_id = shared.get("kpi_indicator_id", FAKE_UUID)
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


@pytest.mark.rbac
async def test_employee_cannot_create_rkap(employee_client: AsyncClient):
    resp = await employee_client.post(
        "/api/v1/rkap",
        json={"year": 2024, "title": "Employee RKAP", "total_budget": 100},
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_employee_cannot_delete_work_card_of_others(employee_client: AsyncClient, shared):
    """Employee tidak bisa hapus work card milik orang lain."""
    # work_card_id dibuat oleh manager_client di test_07
    wc_id = shared.get("work_card_id", FAKE_UUID)
    resp = await employee_client.delete(f"/api/v1/work-cards/{wc_id}")
    # 403 atau 404 — tidak bisa delete
    assert resp.status_code in (403, 404)


@pytest.mark.rbac
async def test_employee_cannot_list_all_users(employee_client: AsyncClient):
    """Employee tidak punya akses ke manajemen user."""
    resp = await employee_client.get("/api/v1/users")
    assert resp.status_code == 403


# ─────────────────────────────────────────────────────────────────────────────
# 4. MANAGER — create/manage work cards + limited master data
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
async def test_manager_can_list_users(manager_client: AsyncClient):
    resp = await manager_client.get("/api/v1/users")
    assert resp.status_code == 200


@pytest.mark.rbac
async def test_manager_can_list_divisions(manager_client: AsyncClient):
    resp = await manager_client.get("/api/v1/divisions")
    assert resp.status_code == 200


@pytest.mark.rbac
async def test_manager_can_create_work_card(manager_client: AsyncClient, seed_users):
    from datetime import date, timedelta
    resp = await manager_client.post(
        "/api/v1/work-cards",
        json={
            "title": "RBAC Manager Work Card",
            "priority": "high",
            "planned_start": date.today().isoformat(),
            "planned_end": (date.today() + timedelta(days=7)).isoformat(),
            "assignee_id": seed_users["employee"]["id"],
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_manager_can_create_kpi_indicator(manager_client: AsyncClient):
    resp = await manager_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-MGR-RBAC-01",
            "name": "Manager RBAC Indicator",
            "category": "internal_process",
            "kpi_type": "quantitative",
            "weight": 15,
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_manager_can_create_rkap(manager_client: AsyncClient):
    resp = await manager_client.post(
        "/api/v1/rkap",
        json={
            "year": 2023,
            "title": "RKAP Manager RBAC Test",
            "total_budget": 50000000,
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_manager_cannot_delete_rkap(manager_client: AsyncClient, shared):
    """Manager tidak punya hak hapus RKAP."""
    rkap_id = shared.get("rkap_id", FAKE_UUID)
    resp = await manager_client.delete(f"/api/v1/rkap/{rkap_id}")
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_manager_cannot_delete_kpi_indicator(manager_client: AsyncClient, shared):
    """Manager tidak bisa hapus KPI indicator."""
    ind_id = shared.get("kpi_indicator_id", FAKE_UUID)
    resp = await manager_client.delete(f"/api/v1/kpi/indicators/{ind_id}")
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_manager_cannot_create_user(manager_client: AsyncClient):
    """Manager tidak bisa membuat user — itu tugas admin."""
    resp = await manager_client.post(
        "/api/v1/users",
        json={
            "email": "manager_creates@pindad.co.id",
            "full_name": "Forbidden User",
            "employee_id": "EMP997",
            "role": "employee",
            "password": "Pass1234!",
        },
    )
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_manager_cannot_delete_division(manager_client: AsyncClient, shared):
    div_id = shared.get("division_id", FAKE_UUID)
    resp = await manager_client.delete(f"/api/v1/divisions/{div_id}")
    assert resp.status_code == 403


# ─────────────────────────────────────────────────────────────────────────────
# 5. ADMIN — master data, users, KPI; tidak bisa super-admin actions
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
async def test_admin_can_list_users(admin_client: AsyncClient):
    resp = await admin_client.get("/api/v1/users")
    assert resp.status_code == 200


@pytest.mark.rbac
async def test_admin_can_create_division(admin_client: AsyncClient):
    resp = await admin_client.post(
        "/api/v1/divisions",
        json={"name": "Divisi RBAC Admin Test", "code": "RBAC-ADM-DIV"},
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_admin_can_create_position(admin_client: AsyncClient, shared):
    div_id = shared.get("division_id") or shared.get("_division_id")
    if not div_id:
        pytest.skip("division_id not set")

    resp = await admin_client.post(
        "/api/v1/positions",
        json={
            "title": "Jabatan RBAC Admin",
            "code": "RBAC-ADM-POS",
            "level": 3,
            "division_id": div_id,
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_admin_can_create_kpi_indicator(admin_client: AsyncClient):
    resp = await admin_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-ADM-RBAC-01",
            "name": "Admin RBAC Indicator",
            "category": "customer",
            "kpi_type": "quantitative",
            "weight": 5,
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_admin_can_create_rkap(admin_client: AsyncClient):
    resp = await admin_client.post(
        "/api/v1/rkap",
        json={
            "year": 2022,
            "title": "RKAP Admin RBAC Test",
            "total_budget": 10000000,
        },
    )
    assert resp.status_code == 201


@pytest.mark.rbac
async def test_admin_can_delete_rkap(admin_client: AsyncClient):
    """Admin bisa delete RKAP (soft delete)."""
    create_resp = await admin_client.post(
        "/api/v1/rkap",
        json={"year": 2021, "title": "RKAP Akan Dihapus Admin RBAC", "total_budget": 100},
    )
    assert create_resp.status_code == 201
    del_id = create_resp.json()["id"]

    del_resp = await admin_client.delete(f"/api/v1/rkap/{del_id}")
    assert del_resp.status_code == 204


@pytest.mark.rbac
async def test_admin_can_delete_kpi_indicator(admin_client: AsyncClient):
    """Admin bisa delete KPI indicator."""
    create_resp = await admin_client.post(
        "/api/v1/kpi/indicators",
        json={
            "code": "KPI-ADM-DEL-RBAC",
            "name": "KPI Dihapus Admin RBAC",
            "category": "learning_growth",
            "kpi_type": "qualitative",
            "weight": 5,
        },
    )
    assert create_resp.status_code == 201
    del_id = create_resp.json()["id"]

    del_resp = await admin_client.delete(f"/api/v1/kpi/indicators/{del_id}")
    assert del_resp.status_code == 204


# ─────────────────────────────────────────────────────────────────────────────
# 6. SUPER ADMIN — akses penuh
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
async def test_super_admin_can_list_users(super_admin_client: AsyncClient):
    resp = await super_admin_client.get("/api/v1/users")
    assert resp.status_code == 200


@pytest.mark.rbac
async def test_super_admin_can_create_user(super_admin_client: AsyncClient, shared):
    """Super admin bisa buat user apapun termasuk admin."""
    div_id = shared.get("division_id") or shared.get("_division_id")
    resp = await super_admin_client.post(
        "/api/v1/users",
        json={
            "email": "sa_created_admin@pindad.co.id",
            "full_name": "SA Created Admin",
            "employee_id": "SAEMP001",
            "role": "admin",
            "password": "Pass1234!",
            "division_id": div_id,
        },
    )
    assert resp.status_code == 201
    assert resp.json()["role"] == "admin"


@pytest.mark.rbac
async def test_super_admin_can_delete_division(super_admin_client: AsyncClient):
    """Super admin bisa delete division yang tidak memiliki users."""
    create_resp = await super_admin_client.post(
        "/api/v1/divisions",
        json={"name": "Divisi SA Delete RBAC", "code": "SA-DEL-DIV"},
    )
    assert create_resp.status_code == 201
    del_id = create_resp.json()["id"]

    del_resp = await super_admin_client.delete(f"/api/v1/divisions/{del_id}")
    assert del_resp.status_code in (204, 409)  # 409 jika ada FK constraint


@pytest.mark.rbac
async def test_super_admin_can_deactivate_user(super_admin_client: AsyncClient, shared):
    """Super admin bisa deactivate user."""
    user_id = shared.get("employee_work_card_id")  # reuse any user id we have
    # Create a fresh user to deactivate
    div_id = shared.get("division_id") or shared.get("_division_id")
    create_resp = await super_admin_client.post(
        "/api/v1/users",
        json={
            "email": "deactivate_target@pindad.co.id",
            "full_name": "Deactivate Target",
            "employee_id": "DEACT001",
            "role": "viewer",
            "password": "Pass1234!",
            "division_id": div_id,
        },
    )
    assert create_resp.status_code == 201
    uid = create_resp.json()["id"]

    deact_resp = await super_admin_client.patch(f"/api/v1/users/{uid}/deactivate")
    assert deact_resp.status_code in (200, 204)


# ─────────────────────────────────────────────────────────────────────────────
# 7. TOKEN TAMPERING — token tidak valid harus 401
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
async def test_tampered_token_rejected(client: AsyncClient):
    """Token yang dimodifikasi harus ditolak."""
    fake_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5OTk5OTk5OS05OTk5LTk5OTktOTk5OS05OTk5OTk5OTk5OTkiLCJleHAiOjk5OTk5OTk5OTl9.fakesignature"
    resp = await client.get(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {fake_token}"},
    )
    assert resp.status_code == 401


@pytest.mark.rbac
async def test_expired_token_rejected(client: AsyncClient):
    """Token expired harus ditolak."""
    # JWT dengan exp=1 (epoch 1970)
    expired_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0IiwiZXhwIjoxfQ.invalid"
    resp = await client.get(
        "/api/v1/work-cards",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert resp.status_code == 401


@pytest.mark.rbac
async def test_malformed_bearer_rejected(client: AsyncClient):
    """Authorization header malformed → 401."""
    resp = await client.get(
        "/api/v1/rkap",
        headers={"Authorization": "NotBearerToken"},
    )
    assert resp.status_code == 401


@pytest.mark.rbac
async def test_empty_bearer_rejected(client: AsyncClient):
    """Bearer tanpa token → 401."""
    resp = await client.get(
        "/api/v1/kpi/indicators",
        headers={"Authorization": "Bearer "},
    )
    assert resp.status_code == 401


# ─────────────────────────────────────────────────────────────────────────────
# 8. CROSS-ROLE: Memastikan role batas atas tidak diakses role bawah
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
@pytest.mark.parametrize("endpoint,method,body", [
    ("/api/v1/users", "POST", {
        "email": "rbac_matrix@pindad.co.id",
        "full_name": "Matrix User",
        "employee_id": "MTX001",
        "role": "employee",
        "password": "Pass1234!",
    }),
    ("/api/v1/divisions", "POST", {"name": "Matrix Div", "code": "MTX-DIV-V2"}),
    ("/api/v1/positions", "POST", {"title": "Matrix Pos", "code": "MTX-POS-V2", "level": 2}),
    ("/api/v1/kpi/indicators", "POST", {
        "code": "KPI-MTX-V",
        "name": "Matrix KPI",
        "category": "financial",
        "kpi_type": "quantitative",
        "weight": 10,
    }),
    ("/api/v1/rkap", "POST", {"year": 2020, "title": "Matrix RKAP", "total_budget": 100}),
])
async def test_viewer_forbidden_on_all_write_endpoints(
    viewer_client: AsyncClient,
    endpoint: str,
    method: str,
    body: dict,
):
    """Viewer mendapat 403 pada semua endpoint write."""
    if method == "POST":
        resp = await viewer_client.post(endpoint, json=body)
    elif method == "PATCH":
        resp = await viewer_client.patch(endpoint, json=body)
    else:
        resp = await viewer_client.delete(endpoint)
    assert resp.status_code == 403, (
        f"Expected 403 but got {resp.status_code} for {method} {endpoint}"
    )


@pytest.mark.rbac
@pytest.mark.parametrize("endpoint,method,body", [
    ("/api/v1/users", "POST", {
        "email": "rbac_emp_matrix@pindad.co.id",
        "full_name": "Emp Matrix",
        "employee_id": "MTX002",
        "role": "employee",
        "password": "Pass1234!",
    }),
    ("/api/v1/divisions", "POST", {"name": "Emp Matrix Div", "code": "MTX-EDIV"}),
    ("/api/v1/positions", "POST", {"title": "Emp Matrix Pos", "code": "MTX-EPOS", "level": 2}),
    ("/api/v1/kpi/indicators", "POST", {
        "code": "KPI-EMP-MTX",
        "name": "Emp Matrix KPI",
        "category": "customer",
        "kpi_type": "quantitative",
        "weight": 10,
    }),
    ("/api/v1/rkap", "POST", {"year": 2019, "title": "Emp Matrix RKAP", "total_budget": 100}),
])
async def test_employee_forbidden_on_master_data_endpoints(
    employee_client: AsyncClient,
    endpoint: str,
    method: str,
    body: dict,
):
    """Employee mendapat 403 pada semua endpoint master data."""
    if method == "POST":
        resp = await employee_client.post(endpoint, json=body)
    else:
        resp = await employee_client.delete(endpoint)
    assert resp.status_code == 403, (
        f"Expected 403 but got {resp.status_code} for {method} {endpoint}"
    )


# ─────────────────────────────────────────────────────────────────────────────
# 9. READ ACCESS — semua role yang terautentikasi bisa GET list resources
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.rbac
@pytest.mark.parametrize("client_fixture", [
    "admin_client", "manager_client", "employee_client", "viewer_client",
])
async def test_all_roles_can_read_work_cards(
    request,
    client_fixture: str,
):
    """Semua role yang login bisa list work cards."""
    c = request.getfixturevalue(client_fixture)
    resp = await c.get("/api/v1/work-cards")
    assert resp.status_code == 200, (
        f"Role {client_fixture} got {resp.status_code} on GET /work-cards"
    )


@pytest.mark.rbac
@pytest.mark.parametrize("client_fixture", [
    "admin_client", "manager_client", "employee_client", "viewer_client",
])
async def test_all_roles_can_read_kpi_indicators(
    request,
    client_fixture: str,
):
    """Semua role yang login bisa list KPI indicators."""
    c = request.getfixturevalue(client_fixture)
    resp = await c.get("/api/v1/kpi/indicators")
    assert resp.status_code == 200


@pytest.mark.rbac
@pytest.mark.parametrize("client_fixture", [
    "admin_client", "manager_client", "employee_client", "viewer_client",
])
async def test_all_roles_can_read_rkap(
    request,
    client_fixture: str,
):
    """Semua role yang login bisa list RKAP."""
    c = request.getfixturevalue(client_fixture)
    resp = await c.get("/api/v1/rkap")
    assert resp.status_code == 200
