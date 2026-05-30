# CLAUDE.md — PMP Horizon

> **Dokumen ini adalah panduan utama pengembangan sistem PMP Horizon.**
> Baca seluruh dokumen ini sebelum membuat perubahan apapun pada codebase.
> Diperbarui setiap ada perubahan arsitektur atau keputusan teknis baru.

---

## Daftar Isi

1. [Gambaran Sistem](#1-gambaran-sistem)
2. [Struktur Monorepo](#2-struktur-monorepo)
3. [Arsitektur & Service Boundaries](#3-arsitektur--service-boundaries)
4. [Tech Stack](#4-tech-stack)
5. [Domain Model & Bounded Contexts](#5-domain-model--bounded-contexts)
6. [Konvensi Kode](#6-konvensi-kode)
7. [API Design Contract](#7-api-design-contract)
8. [Database & Migrasi](#8-database--migrasi)
9. [Autentikasi & Otorisasi](#9-autentikasi--otorisasi)
10. [Docker & Infrastruktur Lokal](#10-docker--infrastruktur-lokal)
11. [Environment Variables](#11-environment-variables)
12. [Testing Strategy](#12-testing-strategy)
13. [Roadmap Microservices](#13-roadmap-microservices)
14. [Keputusan Teknis (ADR)](#14-keputusan-teknis-adr)
15. [Workflow Pengembangan](#15-workflow-pengembangan)
16. [Checklist Sebelum Commit](#16-checklist-sebelum-commit)

---

## 1. Gambaran Sistem

**PMP Horizon** adalah platform manajemen performa dan eksekusi operasional untuk **PT Pindad**.

### Modul Utama

| Modul | Deskripsi | Status |
|-------|-----------|--------|
| **Work Cards** | Kartu tugas karyawan berbasis SLA | ✅ Backend selesai |
| **KPI Management** | Pengelolaan & skoring KPI individu/divisi | ✅ Backend selesai |
| **Dependency Engine** | Execution graph antar work card (topological sort) | ✅ Backend selesai |
| **Approval Workflow** | Multi-level approval dengan audit blockchain hash | 🏗️ Model selesai, endpoint pending |
| **SLA Runtime** | Monitoring SLA real-time + eskalasi (Celery) | 🏗️ Logic selesai, scheduler pending |
| **RKAP** | Rencana Kerja & Anggaran Perusahaan | 🏗️ Model selesai, endpoint pending |
| **Lifecycle Product** | Gate management produk | 🏗️ Model selesai, endpoint pending |
| **Arbitration** | Penyelesaian konflik decision | 🏗️ Model selesai, endpoint pending |
| **Workload Analysis** | Analisis beban kerja per jabatan/divisi | 📋 Planned |

### Aktor / User Roles

| Role | Deskripsi |
|------|-----------|
| `super_admin` | Akses penuh, konfigurasi sistem |
| `admin` | Manajemen user & master data |
| `manager` | Assign work card, lihat KPI divisi, approval |
| `employee` | Input progress, submit KPI score |
| `viewer` | Read-only dashboard |

---

## 2. Struktur Monorepo

```
pmp-horizon/                        ← Root monorepo
│
├── CLAUDE.md                       ← DOKUMEN INI (selalu update)
├── docker-compose.yml              ← Semua service lokal (dev)
├── docker-compose.prod.yml         ← Override untuk production
├── .env.example                    ← Template env vars seluruh project
├── Makefile                        ← Shortcut commands
│
├── backend/                        ← FastAPI service
│   ├── app/
│   │   ├── api/v1/endpoints/       ← Route handlers (HTTP layer saja)
│   │   ├── core/                   ← Config, security, exceptions
│   │   ├── db/                     ← Session, BaseRepository
│   │   ├── models/                 ← SQLAlchemy ORM models
│   │   ├── schemas/                ← Pydantic schemas
│   │   ├── services/               ← Business logic
│   │   ├── utils/                  ← Helper functions
│   │   └── main.py                 ← App factory
│   ├── alembic/                    ← DB migrations
│   ├── tests/
│   │   ├── unit/                   ← Unit tests (service layer)
│   │   └── integration/            ← API integration tests
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                       ← User-facing app (React/Next.js)
│   ├── src/
│   │   ├── app/                    ← Next.js App Router pages
│   │   ├── components/             ← Reusable UI components
│   │   ├── features/               ← Feature-based modules
│   │   │   ├── work-cards/
│   │   │   ├── kpi/
│   │   │   └── dashboard/
│   │   ├── lib/                    ← API client, utils
│   │   ├── hooks/                  ← Custom React hooks
│   │   └── types/                  ← TypeScript types (generated dari OpenAPI)
│   ├── public/
│   ├── Dockerfile
│   └── package.json
│
├── backoffice/                     ← Admin app (React/Next.js)
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── features/
│   │   │   ├── users/
│   │   │   ├── master-data/
│   │   │   ├── kpi-config/
│   │   │   ├── rkap/
│   │   │   └── reports/
│   │   ├── lib/
│   │   └── types/
│   ├── Dockerfile
│   └── package.json
│
└── infra/                          ← Infrastructure as Code (future)
    ├── nginx/
    │   └── nginx.conf              ← Reverse proxy config
    ├── k8s/                        ← Kubernetes manifests (microservices phase)
    └── scripts/
        ├── seed.py                 ← Seed data development
        └── migrate.sh              ← Migration helper
```

### Aturan Kepemilikan Direktori

- `backend/` → tim backend Python, **jangan disentuh** dari frontend dev
- `frontend/` → fitur yang diakses **karyawan biasa** (work card, KPI personal, notifikasi)
- `backoffice/` → fitur **admin/manager** (master data, konfigurasi KPI, RKAP, user management)
- `infra/` → DevOps, jangan diubah tanpa review

---

## 3. Arsitektur & Service Boundaries

### Fase 1 — Monolith (Sekarang)

```
┌─────────────────────────────────────────────────────────────┐
│                        docker-compose                        │
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────────────────┐  │
│  │ frontend │    │backoffice│    │       backend        │  │
│  │ :3000    │    │ :3001    │    │  FastAPI  :8000      │  │
│  └────┬─────┘    └────┬─────┘    └──────────┬───────────┘  │
│       │               │                      │              │
│       └───────────────┴──────────────────────┘              │
│                          REST API                           │
│                                                             │
│  ┌──────────────┐    ┌──────────┐    ┌──────────────────┐  │
│  │  PostgreSQL  │    │  Redis   │    │  Celery Worker   │  │
│  │  :5432       │    │  :6379   │    │  (SLA + notif)   │  │
│  └──────────────┘    └──────────┘    └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Fase 2 — Microservices (Future, lihat [Roadmap](#13-roadmap-microservices))

```
                        ┌─────────────┐
                        │  API Gateway │  (nginx / Kong)
                        │  :80 / :443  │
                        └──────┬───────┘
                               │
           ┌───────────────────┼───────────────────┐
           │                   │                   │
    ┌──────▼──────┐    ┌───────▼──────┐   ┌────────▼──────┐
    │  auth-svc   │    │  task-svc    │   │   kpi-svc     │
    │  :8001      │    │  :8002       │   │   :8003       │
    └─────────────┘    └──────────────┘   └───────────────┘
           │                   │                   │
    ┌──────▼───────────────────▼───────────────────▼───────┐
    │                   Message Bus (Redis Pub/Sub)          │
    └───────────────────────────────────────────────────────┘
```

### Prinsip Arsitektur

1. **Backend adalah single source of truth** — frontend tidak boleh menyimpan state bisnis
2. **API-first** — semua fitur harus bisa diakses via API sebelum dibuat UI-nya
3. **Stateless API** — setiap request membawa JWT, tidak ada session di server
4. **Event-driven untuk side effects** — notifikasi, eskalasi SLA, audit log dikirim via Celery/Redis, bukan synchronous dalam request
5. **Idempotent writes** — operasi POST/PATCH harus aman jika dipanggil ulang dengan data sama

---

## 4. Tech Stack

### Backend

| Komponen | Teknologi | Versi | Alasan |
|----------|-----------|-------|--------|
| Framework | FastAPI | 0.111+ | Async native, OpenAPI auto-generate |
| ORM | SQLAlchemy | 2.0+ | Async support, type-safe mapped_column |
| Database | PostgreSQL | 16 | JSONB, full-text search, partitioning |
| Cache / Queue | Redis | 7 | Session cache, Celery broker |
| Task Queue | Celery | 5.4 | SLA scheduler, async notifications |
| Migration | Alembic | 1.13 | Async-compatible, autogenerate |
| Auth | python-jose + passlib | latest | JWT RS256 ready |
| Validation | Pydantic v2 | 2.7+ | Model-level validation, serialization |
| Server | Uvicorn | 0.30+ | ASGI, production-ready |

### Frontend & Backoffice

| Komponen | Teknologi | Alasan |
|----------|-----------|--------|
| Framework | Next.js 14+ (App Router) | SSR, file-based routing, server actions |
| Language | TypeScript | Type safety, autocomplete |
| UI Library | shadcn/ui + Tailwind CSS | Composable, accessible |
| State | Zustand | Minimal, tidak butuh Redux untuk skala ini |
| Data Fetching | TanStack Query (React Query) | Cache, loading, error state otomatis |
| Forms | React Hook Form + Zod | Validasi client-side konsisten |
| API Client | Auto-generated dari OpenAPI spec | `openapi-typescript-codegen` |
| Charts | Recharts | KPI dashboard, workload analytics |

### Infra

| Komponen | Teknologi |
|----------|-----------|
| Container | Docker + Docker Compose (dev), Kubernetes (prod) |
| Reverse Proxy | Nginx |
| CI/CD | GitLab CI (Pindad internal) |
| Secrets | Environment variables + Docker secrets |

---

## 5. Domain Model & Bounded Contexts

### Entity Relationship (Ringkas)

```
Division (1) ──< Position (N)
Division (1) ──< User (N)
User (1) ──< User (N)                    [manager → subordinates]

KPIIndicator (1) ──< KPITarget (N)
KPITarget (1) ──< KPIScore (N)
User (1) ──< KPIScore (N)

User (1) ──< WorkCard (N)                [assignee]
WorkCard (1) ──< WorkCard (N)            [parent → sub_tasks]
WorkCard (N) ──< WorkCardDependency (N)  [predecessor/successor graph]
WorkCard (1) ──< ApprovalFlow (N)
ApprovalFlow (1) ──< ApprovalStep (N)

RKAP (1) ──< RKAPItem (N)
ProductLifecycle (1) ──< LifecycleGate (N)

Arbitration (N) ──< ArbitrationWorkCard (N) ──> WorkCard
```

### Bounded Contexts

Saat migrasi ke microservices, setiap context menjadi service terpisah:

| Context | Entitas | Service (future) |
|---------|---------|-----------------|
| **Identity** | User, Division, Position | `auth-service` |
| **Task Execution** | WorkCard, WorkCardComment, WorkCardDependency | `task-service` |
| **Performance** | KPIIndicator, KPITarget, KPIScore | `kpi-service` |
| **Governance** | ApprovalFlow, ApprovalStep, Arbitration | `governance-service` |
| **Planning** | RKAP, RKAPItem | `planning-service` |
| **Product** | ProductLifecycle, LifecycleGate | `product-service` |

### Enum Penting

```python
# WorkCard state machine
DRAFT → ASSIGNED → IN_PROGRESS → REVIEW → DONE
                              ↘ CANCELLED
OVERDUE (otomatis via SLA scheduler)

# KPI Score Status
achievement_pct >= 110%  → EXCEED
achievement_pct 90-109%  → ACHIEVE
achievement_pct 70-89%   → BELOW
achievement_pct < 70%    → CRITICAL

# SLA Status (di-update Celery setiap 15 menit)
ON_TRACK  : usage < 75% dari total durasi
AT_RISK   : usage 75-99%
BREACHED  : melewati planned_end
```

---

## 6. Konvensi Kode

### Python (Backend)

```python
# ✅ BENAR — service layer, business logic di sini
class WorkCardService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = WorkCardRepository(WorkCard, db)

    async def create(self, data: WorkCardCreate, created_by_id: UUID) -> WorkCard:
        # Validasi di sini, bukan di endpoint
        if data.parent_id:
            parent = await self.repo.get(data.parent_id)
            if not parent:
                raise not_found("Parent WorkCard", data.parent_id)
        return await self.repo.create({...})

# ✅ BENAR — endpoint tipis, hanya HTTP concern
@router.post("", response_model=WorkCardResponse, status_code=201)
async def create_work_card(
    data: WorkCardCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    svc = WorkCardService(db)
    return await svc.create(data, created_by_id=current_user.id)

# ❌ SALAH — logika bisnis di endpoint
@router.post("")
async def create_work_card(data: WorkCardCreate, db: ...):
    if data.parent_id:  # ← ini seharusnya di service
        ...
```

**Aturan penamaan:**
- File: `snake_case.py`
- Class: `PascalCase`
- Function/variable: `snake_case`
- Constant: `UPPER_SNAKE_CASE`
- Pydantic schema: suffix `Request`/`Response`/`Create`/`Update`
- SQLAlchemy model: nama entitas tanpa suffix (`WorkCard`, bukan `WorkCardModel`)

**Layer hierarchy (tidak boleh dilanggar):**
```
HTTP Request
    ↓
Endpoint (app/api/v1/endpoints/*.py)   ← hanya parsing request, call service
    ↓
Service (app/services/*.py)            ← business logic, validasi domain
    ↓
Repository (app/db/repository.py)      ← query DB
    ↓
Model (app/models/*.py)                ← definisi tabel
```

### TypeScript (Frontend/Backoffice)

```typescript
// ✅ BENAR — feature-based folder, co-location
// frontend/src/features/work-cards/
//   ├── components/WorkCardCard.tsx
//   ├── hooks/useWorkCards.ts
//   ├── api/workCardApi.ts
//   └── index.ts

// ✅ BENAR — React Query untuk data fetching
export function useWorkCards(filters: WorkCardFilters) {
  return useQuery({
    queryKey: ['work-cards', filters],
    queryFn: () => workCardApi.list(filters),
  });
}

// ✅ BENAR — Zod untuk validasi form
const workCardSchema = z.object({
  title: z.string().min(3).max(300),
  planned_start: z.date(),
  planned_end: z.date(),
}).refine(d => d.planned_end > d.planned_start, {
  message: "Deadline harus setelah tanggal mulai",
  path: ["planned_end"],
});

// ❌ SALAH — fetch langsung di component
function WorkCardList() {
  const [cards, setCards] = useState([]);
  useEffect(() => {
    fetch('/api/v1/work-cards').then(...) // ← gunakan React Query
  }, []);
}
```

**Aturan penamaan TypeScript:**
- Component: `PascalCase.tsx`
- Hook: `useCamelCase.ts`
- Util/helper: `camelCase.ts`
- Type/Interface: `PascalCase`, prefix `I` untuk interface tidak digunakan
- API types: auto-generated dari OpenAPI, jangan ditulis manual

---

## 7. API Design Contract

### URL Convention

```
/api/v1/{resource}                    GET list, POST create
/api/v1/{resource}/{id}               GET detail, PATCH update, DELETE
/api/v1/{resource}/{id}/{sub-action}  POST untuk state change

# Contoh
GET    /api/v1/work-cards             list dengan pagination + filter
POST   /api/v1/work-cards             create
GET    /api/v1/work-cards/{id}        detail
PATCH  /api/v1/work-cards/{id}        partial update
DELETE /api/v1/work-cards/{id}        soft delete
POST   /api/v1/work-cards/{id}/status  ubah status (state machine)
POST   /api/v1/work-cards/{id}/progress  update progress %
```

### Response Format

```json
// Single resource
{
  "id": "uuid",
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z",
  ...fields
}

// Paginated list
{
  "items": [...],
  "total": 150,
  "page": 1,
  "size": 20,
  "pages": 8
}

// Error
{
  "detail": "WorkCard with id 'xxx' not found"
}

// Validation error (FastAPI default)
{
  "detail": [
    { "loc": ["body", "planned_end"], "msg": "...", "type": "..." }
  ]
}
```

### HTTP Status Codes

| Status | Kapan |
|--------|-------|
| 200 | GET, PATCH berhasil |
| 201 | POST create berhasil |
| 204 | DELETE berhasil (no body) |
| 400 | Validasi gagal, business rule violation |
| 401 | Token tidak ada / expired |
| 403 | Token valid tapi role tidak cukup |
| 404 | Resource tidak ditemukan |
| 409 | Conflict (duplicate, state conflict) |
| 422 | Pydantic validation error |
| 500 | Unexpected server error |

### Pagination & Filter

Semua endpoint list **wajib** mendukung:
```
?page=1&size=20
?assignee_id=uuid
?status=in_progress
?priority=high
?search=keyword        (full-text, future)
?sort=planned_end&order=asc
```

---

## 8. Database & Migrasi

### Aturan Migrasi

```bash
# SELALU gunakan autogenerate, jangan tulis migrasi manual kecuali terpaksa
alembic revision --autogenerate -m "deskripsi_perubahan"
alembic upgrade head

# Cek migrasi sebelum apply
alembic show head
alembic history

# Rollback 1 step
alembic downgrade -1
```

**Wajib sebelum push:**
1. Jalankan `alembic upgrade head` di database bersih
2. Pastikan `alembic downgrade -1` bisa berjalan (setiap migrasi harus reversible)
3. **Jangan hapus file di `alembic/versions/`** — ini menyebabkan `Can't locate revision` error

### Konvensi Tabel

- Semua tabel pakai **UUID v4** sebagai primary key
- Semua tabel punya `created_at` dan `updated_at` (via `AuditMixin`)
- Tabel yang bisa dihapus user pakai **soft delete** via `SoftDeleteMixin`
- Indeks wajib pada: foreign keys, field yang sering di-filter (`status`, `assignee_id`, dll)
- Tidak ada cascade delete fisik — gunakan soft delete atau nullify FK

### Naming Convention

```sql
-- Tabel: plural snake_case
work_cards, kpi_indicators, approval_flows

-- Kolom FK: {entity}_id
assignee_id, division_id, created_by_id

-- Indeks: ix_{table}_{column}
-- Unique constraint: uq_{table}_{columns}
-- Check constraint: ck_{table}_{description}
```

### Connection Pooling

```python
# backend/app/db/session.py
engine = create_async_engine(
    settings.database_url,
    pool_size=10,          # koneksi aktif
    max_overflow=20,       # koneksi tambahan saat peak
    pool_pre_ping=True,    # deteksi koneksi mati
)
```

Untuk production dengan multiple workers, turunkan `pool_size` per worker:
```
workers=4, pool_size=5 → max 20 koneksi total (aman untuk PostgreSQL default 100)
```

---

## 9. Autentikasi & Otorisasi

### Flow

```
Client → POST /api/v1/auth/login { email, password }
       ← { access_token, token_type: "bearer", expires_in }

Client → GET /api/v1/work-cards
         Header: Authorization: Bearer <token>
       ← data
```

### JWT Payload

```json
{
  "sub": "user-uuid",
  "exp": 1234567890
}
```

Role tidak disimpan di JWT — selalu diambil dari database saat request. Ini memastikan perubahan role langsung efektif tanpa menunggu token expire.

### Role-Based Access Control

```python
# Gunakan dependency factory di endpoint
@router.post("/indicators")
async def create_indicator(
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MANAGER)),
):
    ...

# Untuk ownership check (user hanya bisa edit miliknya)
async def update_work_card(..., current_user: User = Depends(get_current_active_user)):
    wc = await svc.get_or_404(id)
    if wc.assignee_id != current_user.id and current_user.role not in MANAGER_ROLES:
        raise forbidden()
```

### Rencana: Refresh Token (TODO)

Saat ini hanya access token. Untuk production, implementasi:
- `refresh_token` dengan expiry 7 hari (simpan di httpOnly cookie)
- `POST /api/v1/auth/refresh` untuk rotate token
- Blacklist token saat logout (Redis)

---

## 10. Docker & Infrastruktur Lokal

### docker-compose.yml (Root)

File ini di root monorepo, mengatur **semua service sekaligus**:

```yaml
# Struktur service di docker-compose.yml root:
services:
  # Infrastructure
  db:        PostgreSQL :5432
  redis:     Redis :6379

  # Application
  backend:   FastAPI :8000  (build: ./backend)
  frontend:  Next.js :3000  (build: ./frontend)
  backoffice: Next.js :3001 (build: ./backoffice)

  # Workers
  celery-worker:  Celery worker (SLA, notifications)
  celery-beat:    Celery scheduler (periodic tasks)
```

### Port Mapping

| Service | Port Dev | Port Prod |
|---------|----------|-----------|
| backend | 8000 | 8000 (behind nginx) |
| frontend | 3000 | 80/443 (via nginx) |
| backoffice | 3001 | 80/443 (via nginx, subdomain) |
| PostgreSQL | 5432 | tidak expose |
| Redis | 6379 | tidak expose |

### Nginx (infra/nginx/nginx.conf)

```nginx
# Routing rules:
# app.pmp-horizon.pindad.co.id   → frontend :3000
# admin.pmp-horizon.pindad.co.id → backoffice :3001
# api.pmp-horizon.pindad.co.id   → backend :8000
```

### Makefile Shortcuts

```makefile
make up          # docker compose up -d
make down        # docker compose down
make logs        # docker compose logs -f
make migrate     # alembic upgrade head (di container backend)
make seed        # python infra/scripts/seed.py
make test        # pytest backend/tests/
make lint        # ruff + mypy (backend), eslint (frontend)
make gen-types   # generate TypeScript types dari OpenAPI spec
```

---

## 11. Environment Variables

### Hierarki

```
.env.example          ← template, di-commit ke git
.env                  ← nilai aktual, TIDAK di-commit (ada di .gitignore)
docker-compose.yml    ← membaca .env via env_file: .env
```

### Variabel Lengkap

```bash
# ── APP ───────────────────────────────────────────
APP_NAME=PMP Horizon
APP_VERSION=1.0.0
DEBUG=false                        # true hanya di development
SECRET_KEY=                        # min 32 char random, WAJIB diisi
ACCESS_TOKEN_EXPIRE_MINUTES=480    # 8 jam

# ── DATABASE ──────────────────────────────────────
DATABASE_URL=postgresql+asyncpg://pmp_user:pmp_password@db:5432/pmp_horizon
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20

# ── REDIS ─────────────────────────────────────────
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2

# ── CORS ──────────────────────────────────────────
# Pisahkan dengan koma, tanpa spasi
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001

# ── PAGINATION ────────────────────────────────────
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100

# ── EMAIL (untuk notifikasi) ──────────────────────
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
EMAIL_FROM=noreply@pindad.co.id

# ── FRONTEND ──────────────────────────────────────
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=PMP Horizon
```

---

## 12. Testing Strategy

### Piramida Testing

```
         ┌─────────────┐
         │   E2E Tests  │  ← Playwright (critical flows saja)
         └──────┬───────┘
         ┌──────▼───────────────┐
         │  Integration Tests    │  ← FastAPI TestClient + test DB
         └──────┬───────────────┘
    ┌───────────▼──────────────────────────┐
    │          Unit Tests                   │  ← Service layer + utils
    └──────────────────────────────────────┘
```

### Backend Testing

```python
# backend/tests/unit/test_work_card_service.py
# Gunakan pytest-asyncio, mock repository

# backend/tests/integration/test_work_card_api.py
# Gunakan httpx.AsyncClient dengan database test

# Setup: pytest.ini / pyproject.toml
[pytest]
asyncio_mode = auto
testpaths = tests
```

**Coverage target: minimum 70% untuk service layer**

### Test Naming Convention

```python
# test_{what}_{scenario}_{expected_result}
async def test_create_work_card_with_invalid_parent_raises_404():
async def test_change_status_draft_to_assigned_succeeds():
async def test_kpi_score_achievement_pct_calculated_correctly():
```

### Running Tests

```bash
# Backend
cd backend && pytest tests/ -v

# Frontend
cd frontend && npm run test

# Coverage
cd backend && pytest --cov=app --cov-report=html tests/
```

---

## 13. Roadmap Microservices

Saat ini sistem berjalan sebagai **monolith**. Desain codebase sudah disiapkan untuk migrasi ke microservices dengan:

1. **Bounded contexts jelas** (lihat bagian 5)
2. **Tidak ada direct DB join antar context** — akses via API atau event
3. **Enum dan constant diduplikasi** antar service (bukan shared library)

### Urutan Ekstraksi Service

```
Phase 1 (Sekarang): Monolith FastAPI
    → Semua domain dalam 1 codebase

Phase 2: Auth Service dipisah
    backend/ masih ada, tapi auth pindah ke auth-service/
    → backend/ bergantung ke auth-service/ via HTTP

Phase 3: KPI Service dipisah
    kpi-service/ berdiri sendiri dengan DB sendiri
    → task-service/ kirim event "work_card.completed" → kpi-service/ consume

Phase 4: Full microservices
    Setiap bounded context = 1 service
    API Gateway (Kong/nginx) sebagai entry point
    Message bus untuk komunikasi async
```

### Event Catalog (untuk Message Bus)

Saat microservices, ini event yang akan dikirim antar service:

| Event | Publisher | Consumer |
|-------|-----------|----------|
| `work_card.status_changed` | task-service | kpi-service, notification-service |
| `work_card.overdue` | sla-service | notification-service, arbitration-service |
| `kpi_score.submitted` | kpi-service | reporting-service |
| `approval.completed` | governance-service | task-service, notification-service |
| `user.created` | auth-service | semua service |

---

## 14. Keputusan Teknis (ADR)

*Architecture Decision Records — dokumentasi keputusan teknis beserta alasannya.*

### ADR-001: Repository Pattern untuk Database Access

**Keputusan:** Semua akses database melalui `BaseRepository[T]` yang generic.

**Alasan:** Memisahkan business logic dari database access, memudahkan mocking di unit test, dan memungkinkan penggantian database engine tanpa mengubah service layer.

**Konsekuensi:** Setiap model yang butuh query custom membuat subclass `BaseRepository`.

---

### ADR-002: Soft Delete untuk Semua Entitas User-Facing

**Keputusan:** WorkCard, User, dan entitas yang bisa "dihapus" user menggunakan `SoftDeleteMixin` (flag `is_deleted`, `deleted_at`), bukan `DELETE` fisik.

**Alasan:** Audit trail, kemungkinan restore, foreign key integrity. PT Pindad sebagai perusahaan BUMN harus menyimpan riwayat data.

**Konsekuensi:** Semua query **wajib** menambahkan filter `WHERE is_deleted = false`.

---

### ADR-003: Role Diambil dari DB, Bukan JWT

**Keputusan:** JWT hanya menyimpan `user_id`. Role selalu di-query dari database setiap request.

**Alasan:** Perubahan role efektif langsung tanpa menunggu token expire. Security lebih ketat.

**Konsekuensi:** 1 query tambahan per request (dapat di-cache Redis jika perlu).

---

### ADR-004: Async SQLAlchemy 2.0 dari Awal

**Keputusan:** Gunakan `AsyncSession` dan `async_engine` dari awal, bukan sync.

**Alasan:** FastAPI adalah async framework. Mixing sync dan async ORM akan menimbulkan bottleneck. Migrasi dari sync ke async belakangan sangat painful.

**Konsekuensi:** Semua query menggunakan `await`, model tidak bisa dipanggil di context sync.

---

### ADR-005: Monorepo, Bukan Polyrepo

**Keputusan:** Satu repository Git untuk backend, frontend, dan backoffice.

**Alasan:** Untuk tim kecil, monorepo mempermudah: atomic commits lintas service, shared tooling, tidak perlu manage dependency antar repo. Migrasi ke polyrepo bisa dilakukan saat tim membesar.

**Konsekuensi:** CI/CD perlu filter path untuk menjalankan pipeline yang relevan saja (`only: changes: backend/**` dsb).

---

## 15. Workflow Pengembangan

### Branching Strategy

```
main          ← production-ready, protected
develop       ← integrasi semua feature
feature/*     ← pengembangan fitur baru
fix/*         ← bugfix
hotfix/*      ← urgent fix untuk production
```

### Commit Message Convention

```
<type>(<scope>): <description>

type:
  feat      fitur baru
  fix       bugfix
  refactor  refactor tanpa perubahan fitur
  test      tambah/update test
  docs      dokumentasi
  chore     tooling, config, dependency update
  perf      optimisasi performa

scope:
  backend, frontend, backoffice, infra, docs

Contoh:
  feat(backend): add approval workflow endpoints
  fix(backend): handle null assignee_id in SLA update
  feat(frontend): implement work card kanban board
  docs: update CLAUDE.md with microservices roadmap
```

### Code Review Checklist

Sebelum merge ke `develop`:
- [ ] Tidak ada logika bisnis di endpoint layer
- [ ] Semua query filter `is_deleted = false` untuk soft-delete entities
- [ ] Response selalu menggunakan Pydantic schema (bukan return raw model)
- [ ] Error handling menggunakan exception factory dari `app/core/exceptions.py`
- [ ] Migrasi sudah dibuat jika ada perubahan model
- [ ] Unit test untuk service layer yang baru/berubah
- [ ] `CLAUDE.md` diupdate jika ada keputusan arsitektur baru

---

## 16. Checklist Sebelum Commit

### Backend

```bash
# 1. Format & lint
cd backend
ruff check app/ --fix
ruff format app/

# 2. Type check
mypy app/ --ignore-missing-imports

# 3. Test
pytest tests/ -v

# 4. Migrasi (jika ada perubahan model)
alembic revision --autogenerate -m "describe_change"
alembic upgrade head
# Verify downgrade bisa berjalan:
alembic downgrade -1 && alembic upgrade head
```

### Frontend / Backoffice

```bash
cd frontend   # atau backoffice
npm run lint
npm run type-check
npm run test
npm run build   # pastikan tidak ada build error
```

### Docker

```bash
# Test full stack dari root
docker compose up --build -d
# Cek semua service healthy
docker compose ps
# Cek logs tidak ada error
docker compose logs backend --tail=50
```

---

## Appendix: Perintah Berguna

```bash
# === Backend ===
# Jalankan server development
cd backend && uvicorn app.main:app --reload --port 8000

# Lihat semua routes
python -c "from app.api.v1.router import api_router; [print(r.path) for r in api_router.routes]"

# Buat migration
alembic revision --autogenerate -m "nama_perubahan"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1

# Generate SQL tanpa eksekusi
alembic upgrade head --sql

# === Docker ===
# Jalankan dari root monorepo
docker compose up -d
docker compose up -d db redis    # infra saja
docker compose logs -f backend
docker compose exec backend bash

# Migrate di dalam container
docker compose exec backend alembic upgrade head

# Reset database (HATI-HATI)
docker compose down -v           # hapus volume juga
docker compose up -d db
docker compose exec backend alembic upgrade head

# === Frontend ===
cd frontend
npm install
npm run dev              # :3000
npm run generate-types   # regenerate dari OpenAPI spec

# === Backoffice ===
cd backoffice
npm install
npm run dev              # :3001
```

---

*Dokumen ini harus selalu up-to-date. Jika kamu membuat keputusan teknis baru yang tidak ada di sini, **tambahkan ke ADR** sebelum push.*

*Last updated: 2026 — versi awal monorepo setup*
