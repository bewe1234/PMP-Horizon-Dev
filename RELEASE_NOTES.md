# Release Notes — PMP Horizon UAT v1
**Build: 20260528 | PT Pindad (Persero)**

---

## Ringkasan Build Ini

Build `20260528` adalah versi UAT pertama yang diserahkan ke tim IT PT Pindad untuk pengujian penerimaan pengguna (User Acceptance Testing). Build ini mencakup seluruh stack aplikasi: backend FastAPI, frontend Next.js karyawan, backoffice Next.js admin, konfigurasi Docker, migrasi database, seed data produksi, dan paket pengujian otomatis QA.

---

## Fitur yang Tersedia di Build Ini

### Backend (FastAPI :8000)

| Fitur | Endpoint Utama | Status |
|-------|---------------|--------|
| Autentikasi JWT | `POST /api/v1/auth/login` | Selesai |
| Manajemen User | `GET/POST/PATCH /api/v1/users` | Selesai |
| Manajemen Divisi | `GET/POST/PATCH /api/v1/divisions` | Selesai |
| Manajemen Jabatan | `GET/POST/PATCH /api/v1/positions` | Selesai |
| Work Cards + SLA | `GET/POST/PATCH /api/v1/work-cards` | Selesai |
| KPI Indikator | `GET/POST/PATCH /api/v1/kpi/indicators` | Selesai |
| KPI Target | `GET/POST/PATCH /api/v1/kpi/targets` | Selesai |
| KPI Score | `GET/POST/PATCH /api/v1/kpi/scores` | Selesai |
| Dependency Engine | `POST /api/v1/work-cards/{id}/dependencies` | Selesai |
| **Klasifikasi Proyek (PSN/PMN/TL)** | filter `?project_type=` di list work-cards | **Baru di build ini** |
| RKAP | `/api/v1/rkap` | Model selesai, endpoint pending |
| Approval Workflow | `/api/v1/approvals` | Model selesai, endpoint pending |

### Frontend (Next.js :3000) — Aplikasi Karyawan

- Login & autentikasi
- Dashboard personal (work card aktif, KPI score)
- Daftar & detail work card
- Input progress work card
- Kalender work card
- KPI personal (target & skor)
- Notifikasi SLA

### Backoffice (Next.js :3001) — Panel Admin/Manager

- Manajemen user (CRUD)
- Manajemen master data (divisi, jabatan)
- Konfigurasi KPI (indikator, target)
- Dashboard RKAP
- Report & export

---

## Perubahan di Build 20260528

### PATCH-001: Klasifikasi Proyek PSN / PMN / Team Leader

**Latar Belakang:**
PT Pindad memiliki tiga kategori khusus proyek strategis yang membutuhkan pelaporan berbeda ke pemangku kepentingan eksternal:
- **PSN** (Proyek Strategis Nasional): Proyek berdasarkan Perpres/RPJMN, pelaporan ke Kementerian BUMN
- **PMN** (Penyertaan Modal Negara): Proyek berbasis injeksi modal APBN, pelaporan ke DPR/Kemenkeu
- **Team Leader**: Proyek internal yang dipimpin langsung oleh Team Leader tanpa pelaporan eksternal

**Perubahan yang Diterapkan:**

1. **Database** — ENUM `projecttype` ditambahkan, kolom `project_type` (nullable) ditambahkan ke tabel `work_cards` dengan index performa.

2. **Alembic Migration** — File `b2c3d4e5f6a7_add_project_type_to_work_cards.py` ditambahkan ke chain migrasi (setelah `a1b2c3d4e5f6`).

3. **Backend Model** — `ProjectType` enum ditambahkan ke `app/models/enums.py`.

4. **Backend Schema** — Field `project_type` (opsional, nullable) ditambahkan ke `WorkCardBase` dan `WorkCardUpdate`.

5. **Backend Endpoint** — Query parameter `?project_type=psn|pmn|team_leader` tersedia di `GET /api/v1/work-cards` untuk filter dashboard.

6. **Seed Data** — 10 work card contoh ditambahkan ke `seed.py`: 3 PSN, 3 PMN, 4 Team Leader — mencakup data nyata konteks PT Pindad (senjata, amunisi, infrastruktur).

7. **QA Tests** — 7 test case baru di `test_07_work_cards.py` mencakup:
   - Create work card dengan setiap jenis project type
   - Filter work card by project type
   - Work card tanpa project type (backward compatible)
   - Update project type
   - Validasi nilai invalid (expect 422)

8. **Postman Collection** — 8 request baru untuk testing PSN/PMN/Team Leader.

9. **QA Checklist HTML** — TC-07-014 s/d TC-07-022 ditambahkan.

10. **SQL Patch Idempotent** — `infra/postgres/patch_001_project_type.sql` — dapat dijalankan langsung via psql jika ingin bypass Alembic.

**Backward Compatibility:** Kolom `project_type` adalah `NULL` by default. Semua work card existing tidak terpengaruh. Tidak ada breaking change.

---

### Perbaikan Bug di QA Package

1. **`seeds/seed_qa.py`** — Diperbaiki:
   - Import `Priority` → `WorkCardPriority` (nama class yang benar)
   - Tambah field `card_number` yang wajib unik (sebelumnya missing, menyebabkan IntegrityError)
   - Work card QA kini seeded dengan `project_type` yang tepat

---

## Akun Default Setelah Seed

> **WAJIB GANTI PASSWORD** semua akun di bawah setelah first login!

| Role | Email | Password Default |
|------|-------|-----------------|
| SUPER_ADMIN | admin@pindad.co.id | `Pindad@2026` |
| SUPER_ADMIN | dir.utama@pindad.co.id | `Pindad@2026` |
| ADMIN | dir.produksi@pindad.co.id | `Pindad@2026` |
| MANAGER | gm.senjata@pindad.co.id | `Pindad@2026` |
| EMPLOYEE | s4.sjt.mch@pindad.co.id | `Pindad@2026` |

Endpoint ganti password: `PATCH /api/v1/users/{id}/password`

---

## Versi Komponen

| Komponen | Versi |
|----------|-------|
| PostgreSQL | 16-alpine |
| Redis | 7-alpine |
| Python | 3.12 |
| FastAPI | 0.111+ |
| SQLAlchemy | 2.0 async |
| Alembic | 1.13+ |
| Pydantic | v2.7+ |
| Node.js | 20-alpine |
| Next.js | 14+ |

---

## Migrasi Database — Urutan

```
(base) → a1b2c3d4e5f6 → b2c3d4e5f6a7
                Initial    +project_type
```

Jalankan dengan:
```bash
docker compose exec backend alembic upgrade head
```

Atau jika ingin bypass Alembic (fallback):
```bash
docker compose exec db psql -U pmp_user -d pmp_horizon \
    -f /docker-entrypoint-initdb.d/patch_001_project_type.sql
```

---

## File Master Data

| File | Deskripsi |
|------|-----------|
| `master_data/pmp_horizon_uat_v1_20260528_MASTER_DATA.xlsx` | Data master lengkap: divisi, jabatan, pengguna, KPI indikator, target, RKAP |
| `master_data/pmp_horizon_uat_v1_20260528_PATCH_001_project_type.xlsx` | Template work card dengan klasifikasi PSN/PMN/Team Leader |

---

## Diketahui: Fitur Pending (Tidak Termasuk UAT v1)

Fitur berikut modelnya sudah ada di database namun endpoint/UI belum selesai — **tidak akan diuji di UAT v1**:

- Approval Workflow multi-level
- SLA Celery scheduler (eskalasi otomatis)
- RKAP endpoint lengkap
- Lifecycle Product & gate management
- Arbitration
- Workload Analysis dashboard
- Refresh token & blacklisting
- Email notification SMTP

---

*PMP Horizon UAT v1 | Build 20260528 | PT Pindad (Persero)*
*Tim Pengembang PMP Horizon*
