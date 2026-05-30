-- ═══════════════════════════════════════════════════════════════════════════
--  PATCH 001 — Klasifikasi Proyek: PSN / PMN / Team Leader
--  PMP Horizon | PT Pindad (Persero)
--  Tanggal  : 29 Mei 2026
--  Oleh     : Tim Pengembang PMP Horizon
--  Berlaku  : Database pmp_horizon (production) & pmp_horizon_test (QA/UAT)
--
--  Cara menjalankan:
--    psql -U pmp_user -d pmp_horizon -f patch_001_project_type.sql
--
--    Atau via Docker:
--    docker compose exec db psql -U pmp_user -d pmp_horizon \
--        -f /docker-entrypoint-initdb.d/patch_001_project_type.sql
--
--  Idempotent: aman dijalankan berulang (DO blocks cek existence dulu)
-- ═══════════════════════════════════════════════════════════════════════════

BEGIN;

-- ── 0. Verifikasi prerequisite ─────────────────────────────────────────────
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'work_cards'
    ) THEN
        RAISE EXCEPTION
            'PATCH-001 GAGAL: Tabel work_cards tidak ditemukan. '
            'Pastikan schema awal (migration a1b2c3d4e5f6) sudah diterapkan.';
    END IF;
END;
$$;

-- ── 1. Buat ENUM type projecttype (jika belum ada) ─────────────────────────
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_type WHERE typname = 'projecttype'
    ) THEN
        CREATE TYPE projecttype AS ENUM ('psn', 'pmn', 'team_leader');
        RAISE NOTICE 'PATCH-001: ENUM projecttype berhasil dibuat.';
    ELSE
        RAISE NOTICE 'PATCH-001: ENUM projecttype sudah ada — dilewati.';
    END IF;
END;
$$;

-- ── 2. Tambah kolom project_type ke tabel work_cards ──────────────────────
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name   = 'work_cards'
          AND column_name  = 'project_type'
    ) THEN
        ALTER TABLE work_cards
            ADD COLUMN project_type projecttype
            DEFAULT NULL;

        COMMENT ON COLUMN work_cards.project_type IS
            'Klasifikasi proyek PT Pindad: '
            'psn=Proyek Strategis Nasional (Perpres/RPJMN), '
            'pmn=Penyertaan Modal Negara (injeksi modal APBN), '
            'team_leader=Proyek internal dipimpin Team Leader. '
            'NULL = work card biasa tanpa klasifikasi khusus.';

        RAISE NOTICE 'PATCH-001: Kolom project_type berhasil ditambahkan.';
    ELSE
        RAISE NOTICE 'PATCH-001: Kolom project_type sudah ada — dilewati.';
    END IF;
END;
$$;

-- ── 3. Buat index untuk performa filter dashboard ─────────────────────────
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_indexes
        WHERE schemaname = 'public'
          AND tablename  = 'work_cards'
          AND indexname  = 'ix_work_cards_project_type'
    ) THEN
        CREATE INDEX ix_work_cards_project_type
            ON work_cards (project_type)
            WHERE project_type IS NOT NULL;

        RAISE NOTICE 'PATCH-001: Index ix_work_cards_project_type berhasil dibuat.';
    ELSE
        RAISE NOTICE 'PATCH-001: Index ix_work_cards_project_type sudah ada — dilewati.';
    END IF;
END;
$$;

-- ── 4. Catat patch ke tabel alembic_version ───────────────────────────────
-- (Sinkronisasi dengan Alembic agar migrate tidak double-apply)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'alembic_version'
    ) THEN
        IF NOT EXISTS (
            SELECT 1 FROM alembic_version WHERE version_num = 'b2c3d4e5f6a7'
        ) THEN
            UPDATE alembic_version SET version_num = 'b2c3d4e5f6a7';
            RAISE NOTICE 'PATCH-001: alembic_version diperbarui ke b2c3d4e5f6a7.';
        ELSE
            RAISE NOTICE 'PATCH-001: alembic_version sudah b2c3d4e5f6a7 — dilewati.';
        END IF;
    ELSE
        RAISE NOTICE 'PATCH-001: Tabel alembic_version tidak ditemukan — lewati sinkronisasi.';
    END IF;
END;
$$;

COMMIT;

-- ── 5. Verifikasi hasil ────────────────────────────────────────────────────
DO $$
DECLARE
    v_col_exists  BOOLEAN;
    v_type_exists BOOLEAN;
    v_idx_exists  BOOLEAN;
BEGIN
    SELECT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'work_cards' AND column_name = 'project_type'
    ) INTO v_col_exists;

    SELECT EXISTS (
        SELECT 1 FROM pg_type WHERE typname = 'projecttype'
    ) INTO v_type_exists;

    SELECT EXISTS (
        SELECT 1 FROM pg_indexes
        WHERE tablename = 'work_cards' AND indexname = 'ix_work_cards_project_type'
    ) INTO v_idx_exists;

    RAISE NOTICE '═══════════════════════════════════════════════';
    RAISE NOTICE 'PATCH-001 — Hasil Verifikasi:';
    RAISE NOTICE '  ENUM projecttype         : %', CASE WHEN v_type_exists THEN 'OK' ELSE 'GAGAL' END;
    RAISE NOTICE '  Kolom work_cards.project_type : %', CASE WHEN v_col_exists THEN 'OK' ELSE 'GAGAL' END;
    RAISE NOTICE '  Index ix_work_cards_project_type : %', CASE WHEN v_idx_exists THEN 'OK' ELSE 'GAGAL' END;
    RAISE NOTICE '═══════════════════════════════════════════════';

    IF NOT (v_col_exists AND v_type_exists AND v_idx_exists) THEN
        RAISE EXCEPTION 'PATCH-001 GAGAL: Ada komponen yang tidak terpasang. Periksa log di atas.';
    END IF;

    RAISE NOTICE 'PATCH-001 SELESAI — Semua komponen terpasang dengan benar.';
END;
$$;
