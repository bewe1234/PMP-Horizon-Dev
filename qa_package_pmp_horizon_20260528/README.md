# QA Package — PMP Horizon 20260528

Paket pengujian otomatis untuk **PMP Horizon** — platform manajemen performa PT Pindad.

---

## Isi Paket

```
qa_package_pmp_horizon_20260528/
├── tests/
│   ├── test_00_health.py       # Health check & OpenAPI schema
│   ├── test_01_auth.py         # Login, /me, token validation
│   ├── test_02_users.py        # User CRUD + RBAC
│   ├── test_03_divisions.py    # Division CRUD + RBAC
│   ├── test_04_positions.py    # Position CRUD + RBAC
│   ├── test_05_kpi_indicators.py # KPI Indicator CRUD + RBAC
│   ├── test_06_kpi_targets.py  # KPI Target CRUD + RBAC
│   ├── test_07_work_cards.py   # Work Card CRUD + State Machine
│   ├── test_08_rkap.py         # RKAP + Items + absorption_pct
│   └── test_09_rbac.py         # Comprehensive RBAC matrix
│
├── seeds/
│   ├── seed_qa.py              # Standalone seed script
│   └── __init__.py
│
├── postman/
│   └── PMP_Horizon_20260528.postman_collection.json
│
├── conftest.py                 # pytest fixtures (DB, clients, shared state)
├── pytest.ini                  # Test configuration
├── requirements-test.txt       # Test dependencies
├── .env.test                   # Test environment variables
│
├── Dockerfile.runner           # Docker image untuk test runner
├── entrypoint.sh               # Entrypoint container
│
├── QA_CHECKLIST_20260528.html  # Printable QA checklist
├── run_qa.sh                   # Linux/macOS launcher
└── run_qa.bat                  # Windows launcher
```

---

## Prasyarat

- **Docker** ≥ 24 + **Docker Compose** ≥ 2.24
- Git clone monorepo `pmp-horizon/` sudah ada di lokal
- Backend source code ada di `pmp-horizon/backend/`

---

## Cara Menjalankan (Docker — Recommended)

### Opsi 1: One-Command (Linux/macOS)

```bash
cd pmp-horizon
bash qa_package_pmp_horizon_20260528/run_qa.sh
```

### Opsi 2: One-Command (Windows)

```cmd
cd pmp-horizon
qa_package_pmp_horizon_20260528\run_qa.bat
```

### Opsi 3: Manual Docker Compose

```bash
# Dari root monorepo pmp-horizon/
cd pmp-horizon

# 1. Jalankan stack QA (isolated dari production)
docker compose -f docker-compose.qa.yml up -d qa_db qa_backend

# 2. Tunggu backend siap (biasanya 15-30 detik)
docker compose -f docker-compose.qa.yml logs -f qa_backend

# 3. Jalankan test runner
docker compose -f docker-compose.qa.yml run --rm qa_runner

# 4. Lihat report
#    Report HTML tersimpan di: pmp-horizon/qa_reports/qa_report_20260528.html

# 5. Cleanup
docker compose -f docker-compose.qa.yml down -v
```

---

## Port yang Digunakan (Isolated)

| Service       | Port QA | Port Production |
|---------------|---------|-----------------|
| PostgreSQL    | 5433    | 5432            |
| Backend       | 8001    | 8000            |
| Test Runner   | -       | -               |

**QA stack tidak akan konflik dengan production.**

---

## Cara Menjalankan Tanpa Docker (Direct)

Untuk development atau debugging test lokal:

```bash
# 1. Pastikan PostgreSQL test sudah running di port 5432
#    Database: pmp_horizon_test
#    User: qa_user / Password: qa_password

# 2. Install dependencies
cd pmp-horizon
pip install -r backend/requirements.txt
pip install -r qa_package_pmp_horizon_20260528/requirements-test.txt

# 3. Jalankan test
cd qa_package_pmp_horizon_20260528
pytest tests/ -v --tb=short

# 4. Jalankan subset test
pytest tests/test_00_health.py -v              # health saja
pytest -m smoke -v                              # smoke tests
pytest -m rbac -v                              # RBAC tests
pytest -m "crud and not slow" -v               # CRUD test tanpa slow tests
pytest tests/ -k "rkap" -v                    # semua test terkait RKAP
```

---

## Test Markers

| Marker       | Deskripsi |
|--------------|-----------|
| `smoke`      | Test paling kritis — harus selalu pass |
| `crud`       | CRUD operations test |
| `rbac`       | Role-Based Access Control test |
| `auth`       | Authentication & authorization test |
| `integration`| End-to-end integration test |
| `slow`       | Test yang membutuhkan waktu lebih lama |

---

## Seed Data

Script seed untuk populate data test ke database:

```bash
# Jalankan dari root monorepo
PYTHONPATH=backend python qa_package_pmp_horizon_20260528/seeds/seed_qa.py

# Cleanup data QA
PYTHONPATH=backend python qa_package_pmp_horizon_20260528/seeds/seed_qa.py --cleanup

# Atau di dalam container qa_backend
docker exec pmp_qa_backend python /qa/seeds/seed_qa.py
```

**Akun Test yang Dibuat:**

| Role         | Email                          | Password        |
|--------------|--------------------------------|-----------------|
| super_admin  | super_admin_qa@pindad.co.id    | QAPassword123!  |
| admin        | admin_qa@pindad.co.id          | QAPassword123!  |
| manager      | manager_qa@pindad.co.id        | QAPassword123!  |
| employee     | employee_qa@pindad.co.id       | QAPassword123!  |
| viewer       | viewer_qa@pindad.co.id         | QAPassword123!  |

---

## Postman Collection

Import koleksi ke Postman:

1. Buka Postman → **Import**
2. Pilih file: `postman/PMP_Horizon_20260528.postman_collection.json`
3. Set variable `base_url` ke `http://localhost:8001` (QA) atau `http://localhost:8000` (production)
4. Jalankan folder "01 — Auth" terlebih dahulu untuk mendapatkan token
5. Jalankan folder lainnya sesuai urutan

### Collection Runner (Batch)

1. Postman → klik ikon "..." di samping collection
2. **Run collection**
3. Pilih semua request
4. Set **iterations** = 1
5. **Run**

---

## QA Checklist

Buka file `QA_CHECKLIST_20260528.html` di browser untuk:
- Track progress pengujian manual
- Centang test case satu per satu
- Export hasil ke CSV
- Print sebagai dokumen PDF

---

## Struktur Environment Variables

File `.env.test`:

```env
# Database test (QA container: port 5433)
DATABASE_URL=postgresql+asyncpg://qa_user:qa_password@localhost:5432/pmp_horizon_test

# Test-specific settings
SECRET_KEY=qa-secret-key-for-testing-only-do-not-use-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Untuk Docker, `DATABASE_URL` otomatis di-override via `docker-compose.qa.yml` ke:
```
postgresql+asyncpg://qa_user:qa_password@qa_db:5432/pmp_horizon_test
```

---

## Coverage Report

```bash
pytest tests/ --cov=app --cov-report=html:reports/coverage/ -v
# Buka: reports/coverage/index.html
```

---

## Troubleshooting

### Error: `ModuleNotFoundError: No module named 'app'`

Pastikan `PYTHONPATH` sudah include `backend/`:
```bash
export PYTHONPATH=/path/to/pmp-horizon/backend:/path/to/pmp-horizon/qa_package_pmp_horizon_20260528
```

### Error: Database connection refused

Pastikan PostgreSQL test sudah running:
```bash
docker compose -f docker-compose.qa.yml up -d qa_db
# Tunggu 5-10 detik
docker compose -f docker-compose.qa.yml logs qa_db
```

### Error: `alembic.util.exc.CommandError: Can't locate revision`

Jalankan migrasi ulang:
```bash
docker compose -f docker-compose.qa.yml exec qa_backend alembic upgrade head
```

### Test gagal karena `shared` dict kosong

Test yang menggunakan `shared` fixture bergantung pada test sebelumnya.
Jalankan **seluruh suite** (bukan individual test):
```bash
pytest tests/ -v  # bukan pytest tests/test_08_rkap.py saja
```

---

## Laporan

Setelah test selesai:
- **HTML Report**: `reports/qa_report_20260528.html` (juga tersimpan di volume `pmp_qa_reports`)
- **QA Checklist**: `QA_CHECKLIST_20260528.html` (isi manual berdasarkan hasil pytest)

---

## Catatan Keamanan

- Semua akun QA menggunakan password `QAPassword123!` — **hanya untuk testing**
- Database QA terpisah dari production (`pmp_horizon_test` ≠ `pmp_horizon`)
- Jangan gunakan data ini di environment production
- Volume `pmp_qa_pgdata` aman untuk dihapus kapan saja

---

*Build: 20260528 | PT Pindad | QA Team*
