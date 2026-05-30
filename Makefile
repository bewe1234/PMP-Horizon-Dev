# ═══════════════════════════════════════════════════════════════
#  PMP Horizon — Makefile
#  Jalankan dari root monorepo
# ═══════════════════════════════════════════════════════════════

.PHONY: help up down logs restart build \
        migrate migrate-new seed \
        test test-backend lint lint-backend \
        gen-types shell-backend shell-db \
        clean

# Default target
help:
	@echo ""
	@echo "  PMP Horizon — Available Commands"
	@echo "  ─────────────────────────────────────────────────"
	@echo "  Infrastructure"
	@echo "    make up              Start all services"
	@echo "    make up-infra        Start only db + redis"
	@echo "    make down            Stop all services"
	@echo "    make down-v          Stop all + remove volumes (HATI-HATI)"
	@echo "    make restart svc=X   Restart specific service"
	@echo "    make build           Rebuild all images"
	@echo "    make logs            Follow all logs"
	@echo "    make logs svc=X      Follow specific service logs"
	@echo ""
	@echo "  Database"
	@echo "    make migrate         Apply all pending migrations"
	@echo "    make migrate-new m=X Generate new migration (m=nama)"
	@echo "    make seed            Run seed data script"
	@echo ""
	@echo "  Development"
	@echo "    make test            Run all tests"
	@echo "    make test-backend    Run backend tests only"
	@echo "    make lint            Lint all services"
	@echo "    make lint-backend    Lint backend only"
	@echo "    make gen-types       Generate TS types from OpenAPI"
	@echo ""
	@echo "  Utilities"
	@echo "    make shell-backend   Bash shell di container backend"
	@echo "    make shell-db        psql di container postgres"
	@echo "    make clean           Hapus __pycache__, .pyc, dll"
	@echo ""

# ─────────────────────────────────────────────
#  Infrastructure
# ─────────────────────────────────────────────

up:
	docker compose up -d
	@echo "✅ All services started"
	@echo "   Backend:    http://localhost:8000/docs"
	@echo "   Frontend:   http://localhost:3000"
	@echo "   Backoffice: http://localhost:3001"

up-infra:
	docker compose up -d db redis
	@echo "✅ Infrastructure started (db + redis)"

down:
	docker compose down
	@echo "✅ All services stopped"

down-v:
	@echo "⚠️  WARNING: This will delete all database data!"
	@read -p "Lanjutkan? [y/N] " confirm; \
	if [ "$$confirm" = "y" ]; then \
		docker compose down -v; \
		echo "✅ Volumes removed"; \
	else \
		echo "❌ Dibatalkan"; \
	fi

restart:
ifdef svc
	docker compose restart $(svc)
else
	docker compose restart
endif

build:
	docker compose build --no-cache

logs:
ifdef svc
	docker compose logs -f $(svc)
else
	docker compose logs -f
endif

# ─────────────────────────────────────────────
#  Database
# ─────────────────────────────────────────────

migrate:
	docker compose exec backend alembic upgrade head
	@echo "✅ Migrations applied"

migrate-new:
ifndef m
	@echo "❌ Usage: make migrate-new m=deskripsi_perubahan"
	@exit 1
endif
	docker compose exec backend alembic revision --autogenerate -m "$(m)"
	@echo "✅ Migration created: $(m)"

migrate-down:
	docker compose exec backend alembic downgrade -1
	@echo "✅ Rolled back 1 migration"

migrate-history:
	docker compose exec backend alembic history --verbose

seed:
	docker compose exec backend python infra/scripts/seed.py
	@echo "✅ Seed data loaded"

# ─────────────────────────────────────────────
#  Testing
# ─────────────────────────────────────────────

test: test-backend

test-backend:
	docker compose exec backend pytest tests/ -v --tb=short
	@echo "✅ Backend tests complete"

test-backend-cov:
	docker compose exec backend pytest tests/ --cov=app --cov-report=html --cov-report=term-missing
	@echo "✅ Coverage report: backend/htmlcov/index.html"

test-frontend:
	docker compose exec frontend npm run test
	@echo "✅ Frontend tests complete"

# ─────────────────────────────────────────────
#  Lint & Type Check
# ─────────────────────────────────────────────

lint: lint-backend

lint-backend:
	docker compose exec backend ruff check app/ tests/ --fix
	docker compose exec backend ruff format app/ tests/
	@echo "✅ Backend lint complete"

typecheck-backend:
	docker compose exec backend mypy app/ --ignore-missing-imports
	@echo "✅ Backend type check complete"

lint-frontend:
	docker compose exec frontend npm run lint
	@echo "✅ Frontend lint complete"

lint-backoffice:
	docker compose exec backoffice npm run lint
	@echo "✅ Backoffice lint complete"

# ─────────────────────────────────────────────
#  Code Generation
# ─────────────────────────────────────────────

gen-types:
	@echo "📡 Fetching OpenAPI spec from backend..."
	curl -s http://localhost:8000/openapi.json -o /tmp/openapi.json
	@echo "🔧 Generating TypeScript types for frontend..."
	cd frontend && npx openapi-typescript /tmp/openapi.json -o src/types/api.d.ts
	@echo "🔧 Generating TypeScript types for backoffice..."
	cd backoffice && npx openapi-typescript /tmp/openapi.json -o src/types/api.d.ts
	@echo "✅ TypeScript types generated"

# ─────────────────────────────────────────────
#  Utilities
# ─────────────────────────────────────────────

shell-backend:
	docker compose exec backend bash

shell-db:
	docker compose exec db psql -U ${DB_USER:-pmp_user} -d ${DB_NAME:-pmp_horizon}

status:
	docker compose ps

clean:
	find backend/ -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find backend/ -name "*.pyc" -delete 2>/dev/null || true
	find backend/ -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find backend/ -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cleaned build artifacts"
