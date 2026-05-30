# PMP Horizon — Panduan Deployment UAT v1
**Build: 20260528 | PT Pindad (Persero)**

---

## Prasyarat

| Kebutuhan | Versi Minimum | Cek |
|-----------|--------------|-----|
| Docker Desktop | ≥ 24 | `docker --version` |
| Docker Compose | ≥ 2.24 | `docker compose version` |
| RAM tersedia | ≥ 4 GB | — |
| Disk tersedia | ≥ 10 GB | — |
| Port bebas | 5432, 6379, 8000, 3000, 3001 | `netstat -an` |

---

## Struktur Folder

```
pmp_horizon_uat_v1_20260528/
├── DEPLOYMENT_README.md   ← file ini
├── RELEASE_NOTES.md
├── .env.example           ← template variabel lingkungan
├── docker-compose.yml     ← stack production/UAT
├── docker-compose.qa.yml  ← stack QA test runner (isolated)
├── Makefile               ← shortcut commands
├── backend/               ← FastAPI backend
├── frontend/              ← Next.js user app
├── backoffice/            ← Next.js admin panel
├── infra/
│   ├── postgres/
│   │   ├── init.sql                    ← ekstensi PostgreSQL
│   │   └── patch_001_project_type.sql  ← schema patch (jalankan setelah migrate)
│   └── scripts/
│       └── seed.py                     ← seed data produksi PT Pindad
├── qa_package_pmp_horizon_20260528/    ← automated QA tests
└── master_data/
    ├── pmp_horizon_uat_v1_20260528_MASTER_DATA.xlsx
    └── pmp_horizon_uat_v1_20260528_PATCH_001_project_type.xlsx
```

---

## LANGKAH 1 — Konfigurasi Environment

```bash
# Dari folder root pmp_horizon_uat_v1_20260528/
cp .env.example .env
```

Edit file `.env` — wajib ganti nilai berikut:

```env
DB_PASSWORD=<password_kuat_minimal_16_karakter>
```

Edit `backend/.env.example`, simpan sebagai `backend/.env`:

```bash
cp backend/.env.example backend/.env
```

Wajib ganti di `backend/.env`:
```env
SECRET_KEY=<random_string_panjang_minimal_32_karakter>
DATABASE_URL=postgresql+asyncpg://pmp_user:<DB_PASSWORD>@db:5432/pmp_horizon
```

> **Catatan**: nilai `<DB_PASSWORD>` harus sama antara `.env` dan `backend/.env`

---

## LANGKAH 2 — Build & Start Stack

```bash
# Dari root folder:
docker compose up -d --build
```

Tunggu semua service healthy (1-3 menit pertama kali, karena npm install):

```bash
docker compose ps
```

Output yang diharapkan:
```
NAME               STATUS
pmp_postgres       Up (healthy)
pmp_redis          Up (healthy)
pmp_backend        Up (healthy)
pmp_frontend       Up (healthy)
pmp_backoffice     Up (healthy)
```

---

## LANGKAH 3 — Jalankan Migrasi Database

```bash
docker compose exec backend alembic upgrade head
```

Output yang diharapkan:
```
INFO  [alembic.runtime.migration] Running upgrade  -> a1b2c3d4e5f6, Initial schema
INFO  [alembic.runtime.migration] Running upgrade a1b2c3d4e5f6 -> b2c3d4e5f6a7, Add project_type
```

---

## LANGKAH 4 — Jalankan Seed Data

```bash
docker compose exec backend python infra/scripts/seed.py
```

Seed ini membuat:
- Struktur organisasi PT Pindad (Direksi + 4 Divisi Produksi + 5 Divisi Support)
- ~70 user dengan email & jabatan
- 12 KPI Indicator (Financial, Customer, Internal Process, Learning & Growth)
- 10 Work Card contoh (3 PSN + 3 PMN + 4 Team Leader)

Akun default setelah seed:

| Role | Email | Password |
|------|-------|----------|
| SUPER_ADMIN | admin@pindad.co.id | Pindad@2026 |
| SUPER_ADMIN | dir.utama@pindad.co.id | Pindad@2026 |
| ADMIN | dir.produksi@pindad.co.id | Pindad@2026 |
| MANAGER | gm.senjata@pindad.co.id | Pindad@2026 |
| EMPLOYEE | s4.sjt.mch@pindad.co.id | Pindad@2026 |

> **Wajib ganti password** semua akun setelah first login via API `PATCH /api/v1/users/{id}/password`

---

## LANGKAH 5 — Input Master Data

Buka file Excel dan isi data sesuai PT Pindad:

1. `master_data/pmp_horizon_uat_v1_20260528_MASTER_DATA.xlsx`
   - Sheet DIVISI → JABATAN → PENGGUNA → KPI_INDIKATOR → KPI_TARGET → RKAP → RKAP_ITEM
   - Kirimkan ke tim pengembang untuk diimport via API atau script

2. `master_data/pmp_horizon_uat_v1_20260528_PATCH_001_project_type.xlsx`
   - Sheet WORK_CARD → isi data work card dengan klasifikasi PSN / PMN / Team Leader

---

## Akses Aplikasi

| Layanan | URL | Keterangan |
|---------|-----|------------|
| Frontend (User) | http://localhost:3000 | Aplikasi utama karyawan |
| Backoffice (Admin) | http://localhost:3001 | Panel administrasi |
| Backend API | http://localhost:8000 | FastAPI |
| API Dokumentasi | http://localhost:8000/docs | Swagger UI |
| API Redoc | http://localhost:8000/redoc | Redoc |
| Health Check | http://localhost:8000/health | Monitoring |

---

## LANGKAH 6 — Jalankan QA Tests (Opsional, Direkomendasikan)

### Windows:
```cmd
qa_package_pmp_horizon_20260528\run_qa.bat
```

### Linux/macOS:
```bash
bash qa_package_pmp_horizon_20260528/run_qa.sh
```

Report HTML otomatis terbuka di browser setelah selesai.
Lokasi: `qa_reports/qa_report_20260528.html`

### Subset test:
```bash
# Hanya smoke test (paling kritis):
bash qa_package_pmp_horizon_20260528/run_qa.sh --smoke

# Hanya RBAC test:
bash qa_package_pmp_horizon_20260528/run_qa.sh --rbac
```

---

## Makefile Shortcuts

```bash
make up              # Start semua service
make down            # Stop semua service
make migrate         # Jalankan migrasi
make seed            # Jalankan seed data
make logs            # Lihat semua log
make logs svc=backend  # Log spesifik service
make shell-backend   # Masuk bash container backend
make shell-db        # Masuk psql container database
make status          # Status semua container
```

---

## Troubleshooting

### Service tidak healthy setelah `docker compose up`
```bash
# Lihat log service bermasalah:
docker compose logs backend --tail=50
docker compose logs frontend --tail=50

# Restart service tertentu:
docker compose restart backend
```

### Error `alembic upgrade head` gagal
```bash
# Lihat error detail:
docker compose exec backend alembic upgrade head --sql

# Reset (HATI-HATI: data hilang):
docker compose down -v
docker compose up -d db redis
# Tunggu 10 detik
docker compose exec backend alembic upgrade head
```

### Port sudah digunakan
Edit `.env`, ganti port:
```env
BACKEND_PORT=8010      # ganti dari 8000
FRONTEND_PORT=3010     # ganti dari 3000
DB_PORT=5434           # ganti dari 5432
```

### Frontend/Backoffice blank page
```bash
docker compose restart frontend backoffice
# atau rebuild:
docker compose up -d --build frontend backoffice
```

---

## Backup Database

```bash
# Backup:
docker compose exec db pg_dump -U pmp_user pmp_horizon > backup_$(date +%Y%m%d).sql

# Restore:
docker compose exec -T db psql -U pmp_user pmp_horizon < backup_20260528.sql
```

---

## Stop & Cleanup

```bash
# Stop tanpa hapus data:
docker compose down

# Stop + hapus semua data (HATI-HATI):
docker compose down -v
```

---

*PMP Horizon UAT v1 | Build 20260528 | PT Pindad (Persero)*
