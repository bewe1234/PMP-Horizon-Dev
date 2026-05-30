"""
test_02_users.py — User management CRUD + RBAC
Scope: crud, rbac
"""
import pytest
from httpx import AsyncClient


# ── List Users ────────────────────────────────────────────────────────────────

@pytest.mark.crud
async def test_list_users_as_admin_returns_200(admin_client: AsyncClient):
    """Admin dapat melihat daftar user."""
    resp = await admin_client.get("/api/v1/users")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert data["total"] >= 5  # minimal 5 seed users


@pytest.mark.crud
async def test_list_users_pagination(admin_client: AsyncClient):
    """Pagination bekerja: page dan size parameter."""
    resp = await admin_client.get("/api/v1/users?page=1&size=2")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) <= 2
    assert data["size"] == 2
    assert data["page"] == 1


@pytest.mark.crud
async def test_list_users_filter_by_role(admin_client: AsyncClient):
    """Filter users berdasarkan role."""
    resp = await admin_client.get("/api/v1/users?role=manager")
    assert resp.status_code == 200
    data = resp.json()
    for user in data["items"]:
        assert user["role"] == "manager"


@pytest.mark.rbac
async def test_list_users_as_viewer_returns_200(viewer_client: AsyncClient):
    """Viewer dapat melihat list user (read-only)."""
    resp = await viewer_client.get("/api/v1/users")
    assert resp.status_code == 200


# ── Create User ───────────────────────────────────────────────────────────────

@pytest.mark.crud
async def test_create_user_as_admin_success(admin_client: AsyncClient, shared):
    """Admin dapat membuat user baru."""
    payload = {
        "employee_id": "QA-NEW-001",
        "full_name": "User Baru QA",
        "email": "user.baru.qa@pindad.co.id",
        "password": "NewUser123!",
        "role": "employee",
    }
    resp = await admin_client.post("/api/v1/users", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == payload["email"]
    assert data["role"] == "employee"
    assert data["is_active"] is True
    assert "hashed_password" not in data  # password tidak dikembalikan
    shared["new_user_id"] = data["id"]


@pytest.mark.rbac
async def test_create_user_as_employee_returns_403(employee_client: AsyncClient):
    """Employee tidak bisa membuat user → 403."""
    payload = {
        "employee_id": "QA-FORBIDDEN",
        "full_name": "Forbidden User",
        "email": "forbidden.qa@pindad.co.id",
        "password": "Test123!",
        "role": "employee",
    }
    resp = await employee_client.post("/api/v1/users", json=payload)
    assert resp.status_code == 403


@pytest.mark.rbac
async def test_create_user_as_viewer_returns_403(viewer_client: AsyncClient):
    """Viewer tidak bisa membuat user → 403."""
    resp = await viewer_client.post(
        "/api/v1/users",
        json={
            "employee_id": "QA-VW-001",
            "full_name": "Viewer Forbidden",
            "email": "viewer.forbidden@pindad.co.id",
            "password": "Test123!",
            "role": "viewer",
        },
    )
    assert resp.status_code == 403


@pytest.mark.crud
async def test_create_user_duplicate_email_returns_409(admin_client: AsyncClient, seed_users):
    """Buat user dengan email yang sudah ada → 409 Conflict."""
    resp = await admin_client.post(
        "/api/v1/users",
        json={
            "employee_id": "QA-DUP-001",
            "full_name": "Duplikat User",
            "email": seed_users["employee"]["email"],  # email yang sudah ada
            "password": "Test123!",
            "role": "employee",
        },
    )
    assert resp.status_code == 409


@pytest.mark.crud
async def test_create_user_invalid_email_returns_422(admin_client: AsyncClient):
    """Buat user dengan email tidak valid → 422."""
    resp = await admin_client.post(
        "/api/v1/users",
        json={
            "employee_id": "QA-INV-001",
            "full_name": "Invalid Email",
            "email": "bukan-email-valid",
            "password": "Test123!",
            "role": "employee",
        },
    )
    assert resp.status_code == 422


# ── Get User ──────────────────────────────────────────────────────────────────

@pytest.mark.crud
async def test_get_user_by_id_success(admin_client: AsyncClient, shared, seed_users):
    """GET /users/{id} dengan id valid → data user."""
    user_id = seed_users["manager"]["id"]
    resp = await admin_client.get(f"/api/v1/users/{user_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == user_id
    assert data["role"] == "manager"


@pytest.mark.crud
async def test_get_user_nonexistent_returns_404(admin_client: AsyncClient):
    """GET /users/{id} dengan id tidak ada → 404."""
    resp = await admin_client.get("/api/v1/users/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


# ── Update User ───────────────────────────────────────────────────────────────

@pytest.mark.crud
async def test_update_user_as_admin_success(admin_client: AsyncClient, shared):
    """PATCH /users/{id} dengan data valid → updated user."""
    user_id = shared.get("new_user_id")
    if not user_id:
        pytest.skip("new_user_id not set — run test_create_user_as_admin_success first")

    resp = await admin_client.patch(
        f"/api/v1/users/{user_id}",
        json={"full_name": "User Baru QA (Updated)", "phone": "08123456789"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["full_name"] == "User Baru QA (Updated)"
    assert data["phone"] == "08123456789"


@pytest.mark.crud
async def test_deactivate_user(admin_client: AsyncClient, shared):
    """PATCH /users/{id} is_active=false → user dinonaktifkan."""
    user_id = shared.get("new_user_id")
    if not user_id:
        pytest.skip("new_user_id not set")

    resp = await admin_client.patch(
        f"/api/v1/users/{user_id}",
        json={"is_active": False},
    )
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False


@pytest.mark.rbac
async def test_update_user_as_manager_returns_403(manager_client: AsyncClient, seed_users):
    """Manager tidak bisa mengupdate user lain → 403."""
    resp = await manager_client.patch(
        f"/api/v1/users/{seed_users['employee']['id']}",
        json={"full_name": "Coba Edit"},
    )
    assert resp.status_code == 403


# ── Response shape validation ─────────────────────────────────────────────────

@pytest.mark.crud
async def test_user_response_has_required_fields(admin_client: AsyncClient, seed_users):
    """User response memiliki semua field yang diperlukan."""
    resp = await admin_client.get(f"/api/v1/users/{seed_users['admin']['id']}")
    assert resp.status_code == 200
    data = resp.json()
    required_fields = [
        "id", "employee_id", "full_name", "email", "role",
        "is_active", "created_at", "updated_at"
    ]
    for field in required_fields:
        assert field in data, f"Field '{field}' missing from user response"
    assert "hashed_password" not in data
    assert "password" not in data
