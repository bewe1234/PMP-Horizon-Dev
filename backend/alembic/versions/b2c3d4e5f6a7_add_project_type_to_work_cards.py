"""Add project_type to work_cards — PSN / PMN / Team Leader

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-05-29 09:00:00.000000

Menambahkan kolom project_type ke tabel work_cards untuk
klasifikasi proyek PT Pindad:
  - psn         : Proyek Strategis Nasional (Perpres / RPJMN)
  - pmn         : Penyertaan Modal Negara (injeksi modal pemerintah)
  - team_leader : Proyek internal dipimpin Team Leader
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "b2c3d4e5f6a7"
down_revision = "a1b2c3d4e5f6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── 1. Buat PostgreSQL ENUM type ──────────────────────────────────────────
    op.execute(
        "CREATE TYPE projecttype AS ENUM ('psn', 'pmn', 'team_leader')"
    )

    # ── 2. Tambah kolom ke work_cards ─────────────────────────────────────────
    op.add_column(
        "work_cards",
        sa.Column(
            "project_type",
            postgresql.ENUM(
                "psn", "pmn", "team_leader",
                name="projecttype",
                create_type=False,   # sudah dibuat di atas
            ),
            nullable=True,           # nullable: work card lama tidak wajib diisi
            comment="PSN=Proyek Strategis Nasional, PMN=Penyertaan Modal Negara, team_leader=dipimpin Team Leader",
        ),
    )

    # ── 3. Index untuk filter dashboard per project type ──────────────────────
    op.create_index(
        "ix_work_cards_project_type",
        "work_cards",
        ["project_type"],
    )


def downgrade() -> None:
    # ── 1. Hapus index ─────────────────────────────────────────────────────────
    op.drop_index("ix_work_cards_project_type", table_name="work_cards")

    # ── 2. Hapus kolom ─────────────────────────────────────────────────────────
    op.drop_column("work_cards", "project_type")

    # ── 3. Hapus ENUM type ─────────────────────────────────────────────────────
    op.execute("DROP TYPE IF EXISTS projecttype")
