"""
test_01_auth.py — Authentication flows
Scope: smoke, auth
"""
import pytest
from httpx import AsyncClient


@pytest.mark.smoke
@pytest.mark.auth
async def test_login_super_admin_success(client: AsyncClient, seed_users):
    """Login super_admin dengan kredensial benar → 200, dapat token."""
    resp = await client.post(
        "/api/v1/auth/login",
        data={
            "username": seed_users["super_admin"]["email"],
            "password": seed_users["super_admin"]["password"],
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert isinstance(data["expires_in"], int)
    assert len(data["access_token"]) > 20


@pytest.mark.auth
async def test_login_all_roles_success(client: AsyncClient, seed_users):
    """Semua role bisa login dengan kredensial benar."""
    roles = ["super_admin", "admin", "manager", "employee", "viewer"]
    for role in roles:
        resp = await client.post(
            "/api/v1/auth/login",
            data={
                "username": seed_users[role]["email"],
                "password": seed_users[role]["password"],
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        assert resp.status_code == 200, f"Login failed for role {role}: {resp.text}"
        assert "access_token" in resp.json()


@pytest.mark.auth
async def test_login_wrong_password_returns_401(client: AsyncClient, seed_users):
    """Login dengan password salah → 401."""
    resp = await client.post(
        "/api/v1/auth/login",
        data={
            "username": seed_users["admin"]["email"],
            "password": "WrongPassword999!",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 401
    assert "detail" in resp.json()


@pytest.mark.auth
async def test_login_nonexistent_email_returns_401(client: AsyncClient):
    """Login dengan email tidak terdaftar → 401."""
    resp = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "tidak.ada@pindad.co.id",
            "password": "AnyPassword123",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 401


@pytest.mark.auth
async def test_me_returns_current_user(admin_client: AsyncClient):
    """GET /auth/me dengan token valid → data user aktif."""
    resp = await admin_client.get("/api/v1/auth/me")
    assert resp.status_code == 200
    data = resp.json()
    assert "id" in data
    assert data["email"] == "admin_qa@pindad.co.id"
    assert data["role"] == "admin"
    assert data["is_active"] is True


@pytest.mark.auth
async def test_me_without_token_returns_401(client: AsyncClient):
    """GET /auth/me tanpa token → 401."""
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


@pytest.mark.auth
async def test_me_with_invalid_token_returns_401(client: AsyncClient):
    """GET /auth/me dengan token palsu → 401."""
    resp = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer token.palsu.tidak.valid"},
    )
    assert resp.status_code == 401


@pytest.mark.auth
async def test_change_password_success(client: AsyncClient, seed_users):
    """POST /auth/change-password dengan password lama benar → 204."""
    # Login dulu untuk dapatkan token khusus test ini
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={
            "username": seed_users["viewer"]["email"],
            "password": seed_users["viewer"]["password"],
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = login_resp.json()["access_token"]

    resp = await client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "QAPassword123!",
            "new_password": "QANewPassword456!",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 204

    # Reset password kembali supaya test lain tidak terganggu
    login_resp2 = await client.post(
        "/api/v1/auth/login",
        data={
            "username": seed_users["viewer"]["email"],
            "password": "QANewPassword456!",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token2 = login_resp2.json()["access_token"]
    await client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "QANewPassword456!", "new_password": "QAPassword123!"},
        headers={"Authorization": f"Bearer {token2}"},
    )


@pytest.mark.auth
async def test_change_password_wrong_current_returns_400(admin_client: AsyncClient):
    """POST /auth/change-password dengan password lama salah → 400."""
    resp = await admin_client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "PasswordSalah999",
            "new_password": "NewPassword123!",
        },
    )
    assert resp.status_code == 400
