#!/usr/bin/env python3
"""
seed_qa.py — Standalone QA Seed Script
PMP Horizon | qa_package_pmp_horizon_20260528

Penggunaan:
  # Dari root monorepo:
  PYTHONPATH=backend python qa_package_pmp_horizon_20260528/seeds/seed_qa.py

  # Atau dari dalam container qa_backend:
  docker exec pmp_qa_backend python /qa/seeds/seed_qa.py

Script ini membuat:
  - 2 divisi (Divisi QA dan Sub-Divisi QA)
  - 3 jabatan (QA Engineer level 5, QA Lead level 7, QA Manager level 9)
  - 5 akun user (1 per role)
  - 3 KPI indicator
  - 1 RKAP dengan 2 item anggaran
  - 6 Work Card  (2 per project type: PSN, PMN, Team Leader)

Semua data bertanda "QA" agar mudah dibedakan dan dibersihkan.
"""
import os
import sys
import asyncio
import logging
from datetime import date, timedelta

# ── Path setup ───────────────────────────────────────────────────────────────
BACKEND_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "backend")
)
sys.path.insert(0, BACKEND_DIR)
QA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, QA_DIR)

# Load .env.test supaya DATABASE_URL dipakai
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(QA_DIR, ".env.test"))
except ImportError:
    pass  # dotenv tidak wajib jika DATABASE_URL sudah di-set via env

# ── Imports backend ───────────────────────────────────────────────────────────
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from sqlalchemy.pool import NullPool

from app.core.security import hash_password
from app.db.session import Base
from app.models.user import User, Division, Position
from app.models.enums import UserRole, WorkCardStatus, WorkCardPriority, ProjectType

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [SEED] %(levelname)s — %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("seed_qa")

# ── DB Config ─────────────────────────────────────────────────────────────────
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://qa_user:qa_password@localhost:5433/pmp_horizon_test",
)

engine = create_async_engine(DATABASE_URL, echo=False, future=True, poolclass=NullPool)
SessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False, autocommit=False, autoflush=False
)

# ── Seed Data ─────────────────────────────────────────────────────────────────

QA_PASSWORD = "QAPassword123!"

DIVISIONS = [
    {
        "name": "Divisi Quality Assurance",
        "code": "DIV-QA-001",
        "description": "Divisi utama untuk QA testing PMP Horizon",
    },
    {
        "name": "Sub-Divisi QA Testing",
        "code": "DIV-QA-002",
        "description": "Sub-divisi untuk pengujian integrasi",
    },
]

POSITIONS_TEMPLATE = [
    {"title": "QA Engineer",   "code": "POS-QA-ENG",  "level": 5},
    {"title": "QA Lead",       "code": "POS-QA-LEAD", "level": 7},
    {"title": "QA Manager",    "code": "POS-QA-MGR",  "level": 9},
]

TEST_USERS = [
    {
        "employee_id": "QA-SA-001",
        "full_name":   "QA Super Admin",
        "email":       "super_admin_qa@pindad.co.id",
        "role":        UserRole.SUPER_ADMIN,
    },
    {
        "employee_id": "QA-AD-001",
        "full_name":   "QA Admin",
        "email":       "admin_qa@pindad.co.id",
        "role":        UserRole.ADMIN,
    },
    {
        "employee_id": "QA-MG-001",
        "full_name":   "QA Manager",
        "email":       "manager_qa@pindad.co.id",
        "role":        UserRole.MANAGER,
    },
    {
        "employee_id": "QA-EM-001",
        "full_name":   "QA Employee",
        "email":       "employee_qa@pindad.co.id",
        "role":        UserRole.EMPLOYEE,
    },
    {
        "employee_id": "QA-VW-001",
        "full_name":   "QA Viewer",
        "email":       "viewer_qa@pindad.co.id",
        "role":        UserRole.VIEWER,
    },
]

KPI_INDICATORS = [
    {
        "code":        "KPI-SEED-001",
        "name":        "On-Time Delivery Rate",
        "description": "Persentase pengiriman tepat waktu",
        "category":    "financial",
        "kpi_type":    "quantitative",
        "unit":        "%",
        "weight":      20,
    },
    {
        "code":        "KPI-SEED-002",
        "name":        "Work Card Completion Rate",
        "description": "Persentase work card selesai tepat waktu",
        "category":    "internal_process",
        "kpi_type":    "quantitative",
        "unit":        "%",
        "weight":      25,
    },
    {
        "code":        "KPI-SEED-003",
        "name":        "Employee Satisfaction Index",
        "description": "Indeks kepuasan karyawan",
        "category":    "learning_growth",
        "kpi_type":    "qualitative",
        "unit":        "score",
        "weight":      15,
    },
]

# Work Cards — 2 per project type (PSN, PMN, Team Leader)
def build_work_cards(manager_id: str, employee_id: str) -> list[dict]:
    today = date.today()
    return [
        # ── PSN ────────────────────────────────────────────────────────────────
        {
            "card_number":   "WC-QA-PSN-001",
            "title":         "[PSN] Pengembangan Sistem Senjata Strategis",
            "description":   "Proyek Strategis Nasional: pengembangan sistem senjata sesuai Perpres.",
            "priority":      WorkCardPriority.CRITICAL,
            "project_type":  ProjectType.PSN,
            "status":        WorkCardStatus.IN_PROGRESS,
            "planned_start": today,
            "planned_end":   today + timedelta(days=90),
            "created_by_id": manager_id,
            "assignee_id":   employee_id,
            "progress_pct":  30,
        },
        {
            "card_number":   "WC-QA-PSN-002",
            "title":         "[PSN] Riset Material Armor Tingkat Lanjut",
            "description":   "Proyek Strategis Nasional: riset material armor untuk alutsista.",
            "priority":      WorkCardPriority.HIGH,
            "project_type":  ProjectType.PSN,
            "status":        WorkCardStatus.DRAFT,
            "planned_start": today + timedelta(days=7),
            "planned_end":   today + timedelta(days=60),
            "created_by_id": manager_id,
            "progress_pct":  0,
        },
        # ── PMN ────────────────────────────────────────────────────────────────
        {
            "card_number":   "WC-QA-PMN-001",
            "title":         "[PMN] Modernisasi Lini Produksi Amunisi",
            "description":   "PMN: modernisasi lini produksi menggunakan dana PMN APBN 2026.",
            "priority":      WorkCardPriority.HIGH,
            "project_type":  ProjectType.PMN,
            "status":        WorkCardStatus.IN_PROGRESS,
            "planned_start": today,
            "planned_end":   today + timedelta(days=120),
            "created_by_id": manager_id,
            "assignee_id":   employee_id,
            "progress_pct":  15,
        },
        {
            "card_number":   "WC-QA-PMN-002",
            "title":         "[PMN] Pengadaan Mesin CNC Presisi Tinggi",
            "description":   "PMN: pengadaan mesin CNC untuk meningkatkan kapasitas produksi.",
            "priority":      WorkCardPriority.MEDIUM,
            "project_type":  ProjectType.PMN,
            "status":        WorkCardStatus.DRAFT,
            "planned_start": today + timedelta(days=14),
            "planned_end":   today + timedelta(days=75),
            "created_by_id": manager_id,
            "progress_pct":  0,
        },
        # ── Team Leader ────────────────────────────────────────────────────────
        {
            "card_number":   "WC-QA-TL-001",
            "title":         "[TL] Penyusunan SOP Inspeksi Kualitas",
            "description":   "Proyek Team Leader: penyusunan standar SOP inspeksi kualitas produk.",
            "priority":      WorkCardPriority.MEDIUM,
            "project_type":  ProjectType.TEAM_LEADER,
            "status":        WorkCardStatus.IN_PROGRESS,
            "planned_start": today,
            "planned_end":   today + timedelta(days=30),
            "created_by_id": manager_id,
            "assignee_id":   employee_id,
            "progress_pct":  60,
        },
        {
            "card_number":   "WC-QA-TL-002",
            "title":         "[TL] Pelatihan Keselamatan Kerja Triwulan III",
            "description":   "Proyek Team Leader: pelatihan K3 untuk seluruh staf divisi.",
            "priority":      WorkCardPriority.LOW,
            "project_type":  ProjectType.TEAM_LEADER,
            "status":        WorkCardStatus.DRAFT,
            "planned_start": today + timedelta(days=5),
            "planned_end":   today + timedelta(days=21),
            "created_by_id": manager_id,
            "progress_pct":  0,
        },
    ]


# ── Main seeder ───────────────────────────────────────────────────────────────

async def seed_all() -> None:
    log.info("=" * 60)
    log.info("PMP Horizon QA Seed — START")
    log.info(f"Database: {DATABASE_URL[:60]}...")
    log.info("=" * 60)

    async with SessionLocal() as db:

        # ── 1. Create divisions ───────────────────────────────────────────
        log.info("→ Seeding divisions...")
        div_ids: list[str] = []
        for div_data in DIVISIONS:
            existing = await db.execute(
                select(Division).where(Division.code == div_data["code"])
            )
            row = existing.scalar_one_or_none()
            if row:
                log.info(f"  ⏭  Division {div_data['code']} already exists — skipping")
                div_ids.append(str(row.id))
                continue

            div = Division(**div_data)
            db.add(div)
            await db.flush()
            div_ids.append(str(div.id))
            log.info(f"  ✓  Division: {div_data['code']} — {div_data['name']}")

        primary_div_id = div_ids[0]

        # ── 2. Link sub-division to parent ────────────────────────────────
        if len(div_ids) > 1:
            res = await db.execute(
                select(Division).where(Division.code == DIVISIONS[1]["code"])
            )
            sub_div = res.scalar_one_or_none()
            if sub_div and not sub_div.parent_division_id:
                sub_div.parent_division_id = primary_div_id
                log.info(f"  ✓  Sub-division linked to parent")

        # ── 3. Create positions ───────────────────────────────────────────
        log.info("→ Seeding positions...")
        pos_ids: list[str] = []
        for pos_data in POSITIONS_TEMPLATE:
            existing = await db.execute(
                select(Position).where(Position.code == pos_data["code"])
            )
            row = existing.scalar_one_or_none()
            if row:
                log.info(f"  ⏭  Position {pos_data['code']} already exists — skipping")
                pos_ids.append(str(row.id))
                continue

            pos = Position(**pos_data, division_id=primary_div_id)
            db.add(pos)
            await db.flush()
            pos_ids.append(str(pos.id))
            log.info(f"  ✓  Position: {pos_data['code']} — {pos_data['title']} (level {pos_data['level']})")

        # ── 4. Create users ───────────────────────────────────────────────
        log.info("→ Seeding users...")
        created_users: dict[str, dict] = {}
        for i, u_data in enumerate(TEST_USERS):
            existing = await db.execute(
                select(User).where(User.email == u_data["email"])
            )
            row = existing.scalar_one_or_none()
            if row:
                log.info(f"  ⏭  User {u_data['email']} already exists — skipping")
                created_users[u_data["role"].value] = {
                    "id": str(row.id),
                    "email": u_data["email"],
                    "password": QA_PASSWORD,
                }
                continue

            pos_idx = min(i, len(pos_ids) - 1)
            user = User(
                employee_id=u_data["employee_id"],
                full_name=u_data["full_name"],
                email=u_data["email"],
                hashed_password=hash_password(QA_PASSWORD),
                role=u_data["role"],
                is_active=True,
                division_id=primary_div_id,
                position_id=pos_ids[pos_idx] if pos_ids else None,
            )
            db.add(user)
            await db.flush()
            created_users[u_data["role"].value] = {
                "id": str(user.id),
                "email": u_data["email"],
                "password": QA_PASSWORD,
            }
            log.info(f"  ✓  User: {u_data['email']} [{u_data['role'].value}]")

        # ── 5. KPI Indicators ─────────────────────────────────────────────
        log.info("→ Seeding KPI indicators...")
        kpi_ids: list[str] = []
        try:
            from app.models.kpi import KPIIndicator
            for kpi_data in KPI_INDICATORS:
                existing = await db.execute(
                    select(KPIIndicator).where(KPIIndicator.code == kpi_data["code"])
                )
                row = existing.scalar_one_or_none()
                if row:
                    log.info(f"  ⏭  KPI {kpi_data['code']} already exists — skipping")
                    kpi_ids.append(str(row.id))
                    continue

                kpi = KPIIndicator(**kpi_data, is_active=True)
                db.add(kpi)
                await db.flush()
                kpi_ids.append(str(kpi.id))
                log.info(f"  ✓  KPI: {kpi_data['code']} — {kpi_data['name']}")
        except ImportError as e:
            log.warning(f"  ⚠  KPI model not found, skipping: {e}")

        # ── 6. RKAP ───────────────────────────────────────────────────────
        log.info("→ Seeding RKAP...")
        try:
            from app.models.rkap import RKAP, RKAPItem
            existing_rkap = await db.execute(
                select(RKAP).where(RKAP.year == 2026)
            )
            rkap_obj = existing_rkap.scalar_one_or_none()

            if not rkap_obj:
                rkap_obj = RKAP(
                    year=2026,
                    title="RKAP PT Pindad 2026 — QA Seed",
                    description="RKAP yang di-seed oleh script seed_qa.py",
                    total_budget=2_400_000_000_000,
                    status="pending",
                )
                db.add(rkap_obj)
                await db.flush()
                log.info(f"  ✓  RKAP 2026 created")
            else:
                log.info("  ⏭  RKAP 2026 already exists — skipping")

            rkap_item_data = [
                {
                    "rkap_id":       rkap_obj.id,
                    "division_id":   primary_div_id,
                    "activity_name": "Pengadaan Peralatan Produksi [QA Seed]",
                    "budget_planned":   500_000_000,
                    "budget_realized":            0,
                    "q1_target": 125_000_000,
                    "q2_target": 125_000_000,
                    "q3_target": 125_000_000,
                    "q4_target": 125_000_000,
                    "notes": "Item anggaran dari seed_qa.py",
                },
                {
                    "rkap_id":       rkap_obj.id,
                    "division_id":   primary_div_id,
                    "activity_name": "Pelatihan SDM [QA Seed]",
                    "budget_planned":   200_000_000,
                    "budget_realized":  100_000_000,
                    "q1_target": 50_000_000,
                    "q2_target": 50_000_000,
                    "q3_target": 50_000_000,
                    "q4_target": 50_000_000,
                },
            ]
            for item_data in rkap_item_data:
                existing_item = await db.execute(
                    select(RKAPItem).where(
                        RKAPItem.rkap_id == rkap_obj.id,
                        RKAPItem.activity_name == item_data["activity_name"],
                    )
                )
                if not existing_item.scalar_one_or_none():
                    db.add(RKAPItem(**item_data))
                    log.info(f"  ✓  RKAP Item: {item_data['activity_name']}")
                else:
                    log.info(f"  ⏭  RKAP Item exists — skipping")

        except ImportError as e:
            log.warning(f"  ⚠  RKAP model not found, skipping: {e}")

        # ── 7. Work Cards (PSN / PMN / Team Leader) ───────────────────────
        log.info("→ Seeding work cards (PSN / PMN / Team Leader)...")
        try:
            from app.models.work_card import WorkCard

            manager_id  = created_users.get("manager",  {}).get("id")
            employee_id = created_users.get("employee", {}).get("id")

            if manager_id and employee_id:
                for wc_d in build_work_cards(manager_id, employee_id):
                    existing_wc = await db.execute(
                        select(WorkCard).where(WorkCard.card_number == wc_d["card_number"])
                    )
                    if not existing_wc.scalar_one_or_none():
                        db.add(WorkCard(**wc_d))
                        log.info(
                            f"  ✓  WorkCard [{wc_d['project_type'].value.upper():11}] {wc_d['card_number']}"
                        )
                    else:
                        log.info(f"  ⏭  WorkCard {wc_d['card_number']} exists — skipping")
            else:
                log.warning("  ⚠  Manager/Employee not found, skipping work cards")

        except ImportError as e:
            log.warning(f"  ⚠  WorkCard model not found, skipping: {e}")

        # ── Commit all ────────────────────────────────────────────────────
        await db.commit()
        log.info("=" * 60)
        log.info("✅ QA Seed COMPLETE")
        log.info("=" * 60)

        # ── Print credentials ──────────────────────────────────────────────
        log.info("")
        log.info("📋 Test Credentials:")
        log.info(f"   Password semua akun : {QA_PASSWORD}")
        log.info("")
        for role, info in created_users.items():
            log.info(f"   [{role:12}] {info['email']}")
        log.info("")
        log.info(f"   Primary Division ID : {primary_div_id}")
        if pos_ids:
            log.info(f"   First Position ID   : {pos_ids[0]}")
        log.info("")
        log.info("📦 Work Card Classification:")
        log.info("   PSN  (Proyek Strategis Nasional) : WC-QA-PSN-001, WC-QA-PSN-002")
        log.info("   PMN  (Penyertaan Modal Negara)   : WC-QA-PMN-001, WC-QA-PMN-002")
        log.info("   TL   (Team Leader)               : WC-QA-TL-001,  WC-QA-TL-002")


# ── Cleanup helper ────────────────────────────────────────────────────────────

async def cleanup_qa_data() -> None:
    """Hapus semua data QA (untuk keperluan reset)."""
    log.info("🗑  Cleaning up QA data...")
    async with SessionLocal() as db:

        # Work cards
        try:
            from app.models.work_card import WorkCard
            card_numbers = [
                "WC-QA-PSN-001", "WC-QA-PSN-002",
                "WC-QA-PMN-001", "WC-QA-PMN-002",
                "WC-QA-TL-001",  "WC-QA-TL-002",
            ]
            for cn in card_numbers:
                res = await db.execute(select(WorkCard).where(WorkCard.card_number == cn))
                wc = res.scalar_one_or_none()
                if wc:
                    await db.delete(wc)
                    log.info(f"  Deleted work card: {cn}")
        except ImportError:
            pass

        # Users QA
        for u_data in TEST_USERS:
            result = await db.execute(
                select(User).where(User.email == u_data["email"])
            )
            user = result.scalar_one_or_none()
            if user:
                await db.delete(user)
                log.info(f"  Deleted user: {u_data['email']}")

        # Divisions QA (cascade ke positions)
        for div_data in DIVISIONS:
            result = await db.execute(
                select(Division).where(Division.code == div_data["code"])
            )
            div = result.scalar_one_or_none()
            if div:
                await db.delete(div)
                log.info(f"  Deleted division: {div_data['code']}")

        await db.commit()
    log.info("✅ Cleanup complete")


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="PMP Horizon QA Seeder")
    parser.add_argument(
        "--cleanup",
        action="store_true",
        help="Cleanup QA data (hapus semua data QA dari DB)",
    )
    args = parser.parse_args()

    if args.cleanup:
        asyncio.run(cleanup_qa_data())
    else:
        asyncio.run(seed_all())
