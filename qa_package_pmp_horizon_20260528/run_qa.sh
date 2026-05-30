#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
#  run_qa.sh — PMP Horizon QA Launcher
#  Build: 20260528
#
#  Jalankan dari root monorepo:
#    bash qa_package_pmp_horizon_20260528/run_qa.sh
#
#  Opsi:
#    --smoke       Hanya smoke tests
#    --rbac        Hanya RBAC tests
#    --no-cleanup  Jangan cleanup container setelah selesai
#    --seed-only   Hanya jalankan seed, tanpa pytest
#    --report      Buka HTML report setelah selesai (requires xdg-open/open)
# ─────────────────────────────────────────────────────────────────────────────

set -euo pipefail

# ── Colors ───────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
BLUE='\033[0;34m'; CYAN='\033[0;36m'; BOLD='\033[1m'; NC='\033[0m'

# ── Config ────────────────────────────────────────────────────────────────────
COMPOSE_FILE="docker-compose.qa.yml"
RUNNER_SERVICE="qa_runner"
BACKEND_SERVICE="qa_backend"
DB_SERVICE="qa_db"
REPORT_DIR="qa_reports"
REPORT_FILE="${REPORT_DIR}/qa_report_20260528.html"

PYTEST_ARGS="tests/ -v --tb=short --html=reports/qa_report_20260528.html --self-contained-html -p no:cacheprovider"

CLEANUP=true
SEED_ONLY=false
OPEN_REPORT=false
EXTRA_MARKS=""

# ── Parse args ────────────────────────────────────────────────────────────────
for arg in "$@"; do
  case $arg in
    --smoke)       EXTRA_MARKS="-m smoke" ;;
    --rbac)        EXTRA_MARKS="-m rbac" ;;
    --crud)        EXTRA_MARKS="-m crud" ;;
    --no-cleanup)  CLEANUP=false ;;
    --seed-only)   SEED_ONLY=true ;;
    --report)      OPEN_REPORT=true ;;
    --help|-h)
      echo "Penggunaan: $0 [opsi]"
      echo "  --smoke      Hanya jalankan smoke tests"
      echo "  --rbac       Hanya jalankan RBAC tests"
      echo "  --crud       Hanya jalankan CRUD tests"
      echo "  --no-cleanup Jangan hapus container setelah selesai"
      echo "  --seed-only  Hanya jalankan seed script"
      echo "  --report     Buka HTML report setelah selesai"
      exit 0
      ;;
  esac
done

# ── Banner ────────────────────────────────────────────────────────────────────
echo -e "${BOLD}${BLUE}"
echo "  ╔══════════════════════════════════════════════════╗"
echo "  ║     PMP Horizon — QA Test Runner 20260528        ║"
echo "  ║     PT Pindad | Isolated Docker Stack            ║"
echo "  ╚══════════════════════════════════════════════════╝"
echo -e "${NC}"

# ── Check prerequisites ───────────────────────────────────────────────────────
echo -e "${CYAN}▶ Memeriksa prasyarat...${NC}"

if ! command -v docker &>/dev/null; then
  echo -e "${RED}✗ Docker tidak ditemukan. Install Docker terlebih dahulu.${NC}"; exit 1
fi

if ! command -v docker compose &>/dev/null && ! command -v docker-compose &>/dev/null; then
  echo -e "${RED}✗ Docker Compose tidak ditemukan.${NC}"; exit 1
fi

if [ ! -f "$COMPOSE_FILE" ]; then
  echo -e "${RED}✗ File $COMPOSE_FILE tidak ditemukan.${NC}"
  echo "  Pastikan Anda menjalankan script ini dari root monorepo pmp-horizon/"
  exit 1
fi

if [ ! -d "backend" ]; then
  echo -e "${RED}✗ Direktori backend/ tidak ditemukan.${NC}"
  echo "  Pastikan Anda menjalankan script ini dari root monorepo pmp-horizon/"
  exit 1
fi

echo -e "${GREEN}✓ Prasyarat terpenuhi${NC}"

# ── DC command (support both docker compose and docker-compose) ───────────────
if command -v docker compose &>/dev/null; then
  DC="docker compose"
else
  DC="docker-compose"
fi

# ── Cleanup function ──────────────────────────────────────────────────────────
cleanup() {
  if [ "$CLEANUP" = true ]; then
    echo -e "\n${YELLOW}▶ Membersihkan container QA...${NC}"
    $DC -f $COMPOSE_FILE down -v --remove-orphans 2>/dev/null || true
    echo -e "${GREEN}✓ Cleanup selesai${NC}"
  else
    echo -e "\n${YELLOW}ℹ Container QA masih berjalan (--no-cleanup aktif)${NC}"
    echo -e "  Stop manual: ${CYAN}$DC -f $COMPOSE_FILE down -v${NC}"
  fi
}
trap cleanup EXIT

# ── Ensure reports dir ────────────────────────────────────────────────────────
mkdir -p "$REPORT_DIR"

# ── Pull/build images ─────────────────────────────────────────────────────────
echo -e "\n${CYAN}▶ Build image QA runner...${NC}"
$DC -f $COMPOSE_FILE build $RUNNER_SERVICE

# ── Start DB ──────────────────────────────────────────────────────────────────
echo -e "\n${CYAN}▶ Menjalankan database QA (port 5433)...${NC}"
$DC -f $COMPOSE_FILE up -d $DB_SERVICE

echo -e "${YELLOW}  Menunggu PostgreSQL siap...${NC}"
for i in $(seq 1 30); do
  if $DC -f $COMPOSE_FILE exec -T $DB_SERVICE pg_isready -U qa_user -d pmp_horizon_test &>/dev/null; then
    echo -e "${GREEN}✓ PostgreSQL siap${NC}"
    break
  fi
  if [ $i -eq 30 ]; then
    echo -e "${RED}✗ PostgreSQL tidak siap setelah 30 detik${NC}"
    $DC -f $COMPOSE_FILE logs $DB_SERVICE
    exit 1
  fi
  printf "."
  sleep 1
done

# ── Start Backend ─────────────────────────────────────────────────────────────
echo -e "\n${CYAN}▶ Menjalankan backend QA (port 8001)...${NC}"
$DC -f $COMPOSE_FILE up -d $BACKEND_SERVICE

echo -e "${YELLOW}  Menunggu backend siap...${NC}"
for i in $(seq 1 60); do
  if curl -sf http://localhost:8001/health &>/dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend siap di http://localhost:8001${NC}"
    break
  fi
  if [ $i -eq 60 ]; then
    echo -e "${RED}✗ Backend tidak siap setelah 60 detik${NC}"
    echo -e "${YELLOW}Log backend:${NC}"
    $DC -f $COMPOSE_FILE logs --tail=30 $BACKEND_SERVICE
    exit 1
  fi
  printf "."
  sleep 1
done

# ── Seed only mode ────────────────────────────────────────────────────────────
if [ "$SEED_ONLY" = true ]; then
  echo -e "\n${CYAN}▶ Menjalankan seed script...${NC}"
  $DC -f $COMPOSE_FILE exec -T $BACKEND_SERVICE python /qa/seeds/seed_qa.py
  echo -e "${GREEN}✓ Seed selesai${NC}"
  exit 0
fi

# ── Run Tests ─────────────────────────────────────────────────────────────────
echo -e "\n${CYAN}▶ Menjalankan pytest...${NC}"
if [ -n "$EXTRA_MARKS" ]; then
  echo -e "${YELLOW}  Mode: $EXTRA_MARKS${NC}"
fi
echo -e "  ${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# Run test runner container
TEST_EXIT=0
$DC -f $COMPOSE_FILE run --rm \
  -e "PYTEST_EXTRA=${EXTRA_MARKS}" \
  $RUNNER_SERVICE \
  pytest $PYTEST_ARGS $EXTRA_MARKS || TEST_EXIT=$?

echo -e "  ${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# ── Copy report ───────────────────────────────────────────────────────────────
echo -e "\n${CYAN}▶ Mengambil laporan test...${NC}"
# Report sudah di-mount ke qa_reports volume, copy ke local
CONTAINER_ID=$($DC -f $COMPOSE_FILE ps -q $BACKEND_SERVICE 2>/dev/null || echo "")
if [ -n "$CONTAINER_ID" ]; then
  docker cp "${CONTAINER_ID}:/qa/reports/qa_report_20260528.html" "$REPORT_FILE" 2>/dev/null || true
fi

# ── Result ────────────────────────────────────────────────────────────────────
echo ""
if [ $TEST_EXIT -eq 0 ]; then
  echo -e "${GREEN}${BOLD}╔══════════════════════════════╗${NC}"
  echo -e "${GREEN}${BOLD}║  ✅  SEMUA TEST PASS         ║${NC}"
  echo -e "${GREEN}${BOLD}╚══════════════════════════════╝${NC}"
else
  echo -e "${RED}${BOLD}╔══════════════════════════════╗${NC}"
  echo -e "${RED}${BOLD}║  ❌  ADA TEST YANG FAIL      ║${NC}"
  echo -e "${RED}${BOLD}╚══════════════════════════════╝${NC}"
fi

echo ""
echo -e "${CYAN}📋 HTML Report: ${NC}$(pwd)/$REPORT_FILE"
echo -e "${CYAN}🔗 API Docs:    ${NC}http://localhost:8001/docs"
echo ""

# Open report
if [ "$OPEN_REPORT" = true ] && [ -f "$REPORT_FILE" ]; then
  if command -v xdg-open &>/dev/null; then
    xdg-open "$REPORT_FILE"
  elif command -v open &>/dev/null; then
    open "$REPORT_FILE"
  fi
fi

exit $TEST_EXIT
