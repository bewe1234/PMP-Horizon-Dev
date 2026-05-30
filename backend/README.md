# PMP Horizon — Backend API

Performance Management Plant untuk PT Pindad.  
Stack: **FastAPI · PostgreSQL · SQLAlchemy (async) · Alembic · Docker**

---

## Struktur Proyek

```
pmp-horizon/
├── app/
│   ├── api/v1/
│   │   └── endpoints/          # Route handlers (tipis, hanya HTTP layer)
│   │       ├── auth.py
│   │       ├── users.py
│   │       ├── work_cards.py
│   │       ├── kpi.py
│   │       └── dependencies.py
│   ├── core/
│   │   ├── config.py           # Settings via pydantic-settings
│   │   ├── security.py         # JWT + bcrypt
│   │   └── exceptions.py       # Custom exceptions + HTTP factory
│   ├── db/
│   │   ├── session.py          # Async engine + Base + get_db()
│   │   └── repository.py       # Generic BaseRepository[T]
│   ├── models/                 # SQLAlchemy ORM models
│   │   ├── enums.py            # Semua Enum domain
│   │   ├── mixins.py           # UUIDMixin, TimestampMixin, SoftDeleteMixin
│   │   ├── user.py             # User, Division, Position
│   │   ├── kpi.py              # KPIIndicator, KPITarget, KPIScore
│   │   ├── work_card.py        # WorkCard, WorkCardComment
│   │   ├── approval.py         # ApprovalFlow, ApprovalStep
│   │   ├── dependency.py       # WorkCardDependency
│   │   ├── rkap.py             # RKAP, RKAPItem, ProductLifecycle, LifecycleGate
│   │   └── arbitration.py      # Arbitration, ArbitrationWorkCard
│   ├── schemas/                # Pydantic request/response schemas
│   │   ├── base.py             # BaseSchema, PaginationParams, PaginatedResponse
│   │   ├── user.py
│   │   ├── work_card.py
│   │   └── kpi.py
│   ├── services/               # Business logic layer
│   │   ├── auth_service.py     # Auth + FastAPI dependencies
│   │   ├── work_card_service.py
│   │   ├── kpi_service.py
│   │   └── dependency_service.py
│   └── main.py                 # App factory
├── alembic/                    # Database migrations
├── tests/
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## Quick Start (Local)

### 1. Clone & Setup environment

```bash
cp .env.example .env
# Edit .env sesuai konfigurasi lokal
```

### 2. Jalankan database & redis

```bash
docker compose up db redis -d
```

### 3. Install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
# atau: venv\Scripts\activate   # Windows

pip install -r requirements.txt
```

### 4. Run migrations

```bash
# Generate migration pertama (dari model yang ada)
alembic revision --autogenerate -m "initial schema"

# Apply migrations
alembic upgrade head
```

### 5. Jalankan server

```bash
uvicorn app.main:app --reload --port 8000
```

API docs tersedia di: http://localhost:8000/docs

---

## API Endpoints

### Auth
| Method | Path | Deskripsi |
|--------|------|-----------|
| POST | `/api/v1/auth/login` | Login → JWT token |
| GET | `/api/v1/auth/me` | Info user aktif |
| POST | `/api/v1/auth/change-password` | Ganti password |

### Users & Org
| Method | Path | Deskripsi |
|--------|------|-----------|
| GET/POST | `/api/v1/users` | List / create user |
| GET/PATCH | `/api/v1/users/{id}` | Detail / update user |
| GET/POST | `/api/v1/divisions` | Struktur organisasi |
| GET/POST | `/api/v1/positions` | Jabatan |

### Work Cards
| Method | Path | Deskripsi |
|--------|------|-----------|
| GET/POST | `/api/v1/work-cards` | List / create |
| GET | `/api/v1/work-cards/my-tasks` | Task milik user aktif |
| GET/PATCH/DELETE | `/api/v1/work-cards/{id}` | Detail / update / hapus |
| POST | `/api/v1/work-cards/{id}/status` | State machine transition |
| POST | `/api/v1/work-cards/{id}/progress` | Update progress % |
| GET/POST | `/api/v1/work-cards/{id}/comments` | Komentar |

### KPI Management
| Method | Path | Deskripsi |
|--------|------|-----------|
| GET/POST | `/api/v1/kpi/indicators` | Master KPI |
| GET/PATCH | `/api/v1/kpi/indicators/{id}` | Detail / update |
| GET/POST | `/api/v1/kpi/targets` | Target per user/divisi |
| POST | `/api/v1/kpi/scores` | Submit realisasi |
| GET | `/api/v1/kpi/dashboard/{user_id}` | Dashboard scoring |
| GET | `/api/v1/kpi/dashboard/me/summary` | Dashboard user aktif |

### Dependency Engine
| Method | Path | Deskripsi |
|--------|------|-----------|
| POST | `/api/v1/dependencies` | Tambah dependency |
| DELETE | `/api/v1/dependencies` | Hapus dependency |
| GET | `/api/v1/dependencies/card/{id}` | Predecessors & successors |
| POST | `/api/v1/dependencies/execution-order` | Topological sort |

---

## Design Decisions

### Repository Pattern
Semua akses DB melalui `BaseRepository[T]` yang generic. Service layer tidak pernah mengeksekusi query langsung (kecuali kasus kompleks dengan join). Ini memudahkan unit testing dengan mock.

### State Machine WorkCard
Transisi status WorkCard divalidasi secara ketat:
```
DRAFT → ASSIGNED → IN_PROGRESS → REVIEW → DONE
                              ↘ CANCELLED
```

### KPI Scoring Formula
```
achievement_pct = (actual_value / target_value) × 100
weighted_score  = achievement_pct × indicator.weight / 100

Status:
  EXCEED   ≥ 110%
  ACHIEVE  90–109%
  BELOW    70–89%
  CRITICAL < 70%
```

### Dependency Engine
Menggunakan **Kahn's Algorithm** (BFS topological sort) untuk menentukan urutan eksekusi. Cycle detection via DFS sebelum setiap insert dependency baru.

---

## Roadmap Pengembangan Lanjut

- [ ] Approval Workflow endpoints (multi-level + chain hash audit)
- [ ] RKAP endpoints (budget tracking, quarterly targets)
- [ ] Product Lifecycle / Gate Management endpoints
- [ ] Arbitration endpoints
- [ ] Workload Analysis (heatmap per jabatan/divisi)
- [ ] SLA Runtime scheduler (Celery Beat)
- [ ] Notification service (email/push saat SLA at-risk)
- [ ] Reporting endpoints (export PDF/Excel)
- [ ] WebSocket untuk real-time update progress
