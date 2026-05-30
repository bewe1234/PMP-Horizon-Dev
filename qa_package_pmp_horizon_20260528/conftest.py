"""
conftest.py — PMP Horizon QA Package 20260528
Fixtures untuk seluruh test suite.
"""
import os
import sys
import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool

# ── Pastikan backend/ ada di sys.path ────────────────────────────────────────
BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..", "backend")
sys.path.insert(0, BACKEND_DIR)

# Load .env.test sebelum import app
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env.test"))

# ── Import setelah env loaded ─────────────────────────────────────────────────
from app.main import create_app
from app.db.session import Base, get_db
from app.core.security import hash_password

# ── Test DB Engine ────────────────────────────────────────────────────────────
TEST_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./test_qa.db"
)

# NullPool karena tiap test buka/tutup koneksi
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    future=True,
    poolclass=NullPool,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# ── Session-scoped DB setup/teardown ─────────────────────────────────────────
@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():
    """Buat semua tabel sebelum test session, drop setelah selesai."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest_asyncio.fixture(scope="session")
async def seed_users():
    """
    Seed akun test untuk semua role.
    Session-scoped supaya dibuat sekali dan dipakai semua test.
    """
    from app.models.user import User, Division, Position
    from app.models.enums import UserRole

    async with TestSessionLocal() as db:
        # Buat divisi test
        div = Division(
            name="Divisi QA Test",
            code="DIV-QA",
            description="Divisi untuk keperluan QA testing",
        )
        db.add(div)
        await db.flush()

        # Buat jabatan test
        pos = Position(
            title="QA Engineer",
            code="POS-QA",
            level=5,
            division_id=div.id,
        )
        db.add(pos)
        await db.flush()

        # Buat user untuk tiap role
        users = {}
        test_accounts = [
            ("super_admin_qa@pindad.co.id", "QA Super Admin", UserRole.SUPER_ADMIN, "QAAdmin001"),
            ("admin_qa@pindad.co.id",       "QA Admin",       UserRole.ADMIN,       "QAAdmin002"),
            ("manager_qa@pindad.co.id",     "QA Manager",     UserRole.MANAGER,     "QAMgr001"),
            ("employee_qa@pindad.co.id",    "QA Employee",    UserRole.EMPLOYEE,    "QAEmp001"),
            ("viewer_qa@pindad.co.id",      "QA Viewer",      UserRole.VIEWER,      "QAView001"),
        ]

        for email, name, role, emp_id in test_accounts:
            u = User(
                employee_id=emp_id,
                full_name=name,
                email=email,
                hashed_password=hash_password("QAPassword123!"),
                role=role,
                is_active=True,
                division_id=div.id,
                position_id=pos.id,
            )
            db.add(u)
            users[role.value] = {"email": email, "password": "QAPassword123!", "id": None}

        await db.commit()

        # Retrieve IDs
        from sqlalchemy import select
        for role_val, info in users.items():
            result = await db.execute(select(User).where(User.email == info["email"]))
            user_obj = result.scalar_one()
            users[role_val]["id"] = str(user_obj.id)

        # Simpan division_id dan position_id
        users["_division_id"] = str(div.id)
        users["_position_id"] = str(pos.id)

    return users


# ── App fixture ───────────────────────────────────────────────────────────────
@pytest_asyncio.fixture(scope="session")
async def app(setup_database):
    """FastAPI app dengan database override."""
    fastapi_app = create_app()

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with TestSessionLocal() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    fastapi_app.dependency_overrides[get_db] = override_get_db
    return fastapi_app


# ── HTTP Client fixtures ──────────────────────────────────────────────────────
@pytest_asyncio.fixture(scope="session")
async def client(app) -> AsyncGenerator[AsyncClient, None]:
    """HTTP client tanpa autentikasi."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


async def _get_token(client: AsyncClient, email: str, password: str) -> str:
    """Helper: login dan ambil token."""
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed for {email}: {resp.text}"
    return resp.json()["access_token"]


@pytest_asyncio.fixture(scope="session")
async def super_admin_client(app, seed_users) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await _get_token(ac, seed_users["super_admin"]["email"], seed_users["super_admin"]["password"])
        ac.headers.update({"Authorization": f"Bearer {token}"})
        yield ac


@pytest_asyncio.fixture(scope="session")
async def admin_client(app, seed_users) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await _get_token(ac, seed_users["admin"]["email"], seed_users["admin"]["password"])
        ac.headers.update({"Authorization": f"Bearer {token}"})
        yield ac


@pytest_asyncio.fixture(scope="session")
async def manager_client(app, seed_users) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await _get_token(ac, seed_users["manager"]["email"], seed_users["manager"]["password"])
        ac.headers.update({"Authorization": f"Bearer {token}"})
        yield ac


@pytest_asyncio.fixture(scope="session")
async def employee_client(app, seed_users) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await _get_token(ac, seed_users["employee"]["email"], seed_users["employee"]["password"])
        ac.headers.update({"Authorization": f"Bearer {token}"})
        yield ac


@pytest_asyncio.fixture(scope="session")
async def viewer_client(app, seed_users) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await _get_token(ac, seed_users["viewer"]["email"], seed_users["viewer"]["password"])
        ac.headers.update({"Authorization": f"Bearer {token}"})
        yield ac


# ── Shared state untuk antar test ────────────────────────────────────────────
@pytest.fixture(scope="session")
def shared():
    """Dict bersama untuk menyimpan ID yang dibuat antar test."""
    return {}
