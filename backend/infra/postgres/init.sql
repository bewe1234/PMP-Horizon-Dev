-- ═══════════════════════════════════════════════════════════════
--  PMP Horizon — PostgreSQL Init Script
--  Dijalankan otomatis saat container db pertama kali dibuat
-- ═══════════════════════════════════════════════════════════════

-- Extension yang dibutuhkan
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";    -- untuk full-text search (future)
CREATE EXTENSION IF NOT EXISTS "unaccent";   -- untuk search tanpa aksen

-- Set timezone
SET timezone = 'Asia/Jakarta';
