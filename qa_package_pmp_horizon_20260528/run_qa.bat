@echo off
REM ─────────────────────────────────────────────────────────────────────────────
REM  run_qa.bat — PMP Horizon QA Launcher (Windows)
REM  Build: 20260528
REM
REM  Jalankan dari root monorepo pmp-horizon\:
REM    qa_package_pmp_horizon_20260528\run_qa.bat
REM
REM  Opsi:
REM    smoke       Hanya smoke tests
REM    rbac        Hanya RBAC tests
REM    crud        Hanya CRUD tests
REM    no-cleanup  Jangan cleanup container setelah selesai
REM ─────────────────────────────────────────────────────────────────────────────

setlocal enabledelayedexpansion

REM ── Config ────────────────────────────────────────────────────────────────────
set COMPOSE_FILE=docker-compose.qa.yml
set RUNNER_SERVICE=qa_runner
set BACKEND_SERVICE=qa_backend
set DB_SERVICE=qa_db
set REPORT_DIR=qa_reports
set REPORT_FILE=%REPORT_DIR%\qa_report_20260528.html
set EXTRA_MARKS=
set CLEANUP=true

REM ── Parse args ────────────────────────────────────────────────────────────────
:parse_args
if "%1"=="" goto after_args
if "%1"=="smoke"       set EXTRA_MARKS=-m smoke
if "%1"=="rbac"        set EXTRA_MARKS=-m rbac
if "%1"=="crud"        set EXTRA_MARKS=-m crud
if "%1"=="no-cleanup"  set CLEANUP=false
if "%1"=="--help"      goto show_help
shift
goto parse_args

:show_help
echo Penggunaan: run_qa.bat [opsi]
echo   smoke       Hanya jalankan smoke tests
echo   rbac        Hanya jalankan RBAC tests
echo   crud        Hanya jalankan CRUD tests
echo   no-cleanup  Jangan hapus container setelah selesai
exit /b 0

:after_args

REM ── Banner ────────────────────────────────────────────────────────────────────
echo.
echo  ╔══════════════════════════════════════════════════╗
echo  ║     PMP Horizon — QA Test Runner 20260528        ║
echo  ║     PT Pindad ^| Isolated Docker Stack            ║
echo  ╚══════════════════════════════════════════════════╝
echo.

REM ── Check prerequisites ───────────────────────────────────────────────────────
echo [INFO] Memeriksa prasyarat...

where docker >nul 2>&1
if %errorlevel% neq 0 (
  echo [ERROR] Docker tidak ditemukan. Install Docker Desktop terlebih dahulu.
  exit /b 1
)

if not exist "%COMPOSE_FILE%" (
  echo [ERROR] File %COMPOSE_FILE% tidak ditemukan.
  echo         Pastikan Anda menjalankan script ini dari root monorepo pmp-horizon\
  exit /b 1
)

if not exist "backend" (
  echo [ERROR] Direktori backend\ tidak ditemukan.
  echo         Pastikan Anda menjalankan script ini dari root monorepo pmp-horizon\
  exit /b 1
)

echo [OK] Prasyarat terpenuhi

REM ── Ensure reports dir ────────────────────────────────────────────────────────
if not exist "%REPORT_DIR%" mkdir "%REPORT_DIR%"

REM ── Build images ──────────────────────────────────────────────────────────────
echo.
echo [INFO] Build image QA runner...
docker compose -f %COMPOSE_FILE% build %RUNNER_SERVICE%
if %errorlevel% neq 0 (
  echo [ERROR] Build image gagal
  exit /b 1
)

REM ── Start DB ──────────────────────────────────────────────────────────────────
echo.
echo [INFO] Menjalankan database QA (port 5433)...
docker compose -f %COMPOSE_FILE% up -d %DB_SERVICE%
if %errorlevel% neq 0 (
  echo [ERROR] Gagal menjalankan database QA
  exit /b 1
)

echo [INFO] Menunggu PostgreSQL siap...
set /a ATTEMPTS=0
:wait_db
set /a ATTEMPTS+=1
if %ATTEMPTS% gtr 30 (
  echo [ERROR] PostgreSQL tidak siap setelah 30 detik
  docker compose -f %COMPOSE_FILE% logs %DB_SERVICE%
  goto cleanup
)
docker compose -f %COMPOSE_FILE% exec -T %DB_SERVICE% pg_isready -U qa_user -d pmp_horizon_test >nul 2>&1
if %errorlevel% neq 0 (
  timeout /t 1 /nobreak >nul
  goto wait_db
)
echo [OK] PostgreSQL siap

REM ── Start Backend ─────────────────────────────────────────────────────────────
echo.
echo [INFO] Menjalankan backend QA (port 8001)...
docker compose -f %COMPOSE_FILE% up -d %BACKEND_SERVICE%
if %errorlevel% neq 0 (
  echo [ERROR] Gagal menjalankan backend QA
  goto cleanup
)

echo [INFO] Menunggu backend siap...
set /a ATTEMPTS=0
:wait_backend
set /a ATTEMPTS+=1
if %ATTEMPTS% gtr 60 (
  echo [ERROR] Backend tidak siap setelah 60 detik
  docker compose -f %COMPOSE_FILE% logs --tail=30 %BACKEND_SERVICE%
  goto cleanup
)
curl -sf http://localhost:8001/health >nul 2>&1
if %errorlevel% neq 0 (
  timeout /t 1 /nobreak >nul
  goto wait_backend
)
echo [OK] Backend siap di http://localhost:8001

REM ── Run Tests ─────────────────────────────────────────────────────────────────
echo.
echo [INFO] Menjalankan pytest...
if not "%EXTRA_MARKS%"=="" echo [INFO] Mode: %EXTRA_MARKS%
echo ────────────────────────────────────────────────────────

docker compose -f %COMPOSE_FILE% run --rm %RUNNER_SERVICE% ^
  pytest tests/ -v --tb=short ^
  --html=reports/qa_report_20260528.html ^
  --self-contained-html ^
  -p no:cacheprovider %EXTRA_MARKS%

set TEST_EXIT=%errorlevel%

echo ────────────────────────────────────────────────────────

REM ── Result ────────────────────────────────────────────────────────────────────
echo.
if %TEST_EXIT% equ 0 (
  echo ╔══════════════════════════════╗
  echo ║  SEMUA TEST PASS             ║
  echo ╚══════════════════════════════╝
) else (
  echo ╔══════════════════════════════╗
  echo ║  ADA TEST YANG FAIL          ║
  echo ╚══════════════════════════════╝
)

echo.
echo HTML Report : %cd%\%REPORT_FILE%
echo API Docs    : http://localhost:8001/docs
echo.

REM Buka report di browser default
if exist "%REPORT_FILE%" (
  echo [INFO] Membuka laporan di browser...
  start "" "%REPORT_FILE%"
)

REM ── Cleanup ───────────────────────────────────────────────────────────────────
:cleanup
if "%CLEANUP%"=="true" (
  echo.
  echo [INFO] Membersihkan container QA...
  docker compose -f %COMPOSE_FILE% down -v --remove-orphans 2>nul
  echo [OK] Cleanup selesai
) else (
  echo.
  echo [INFO] Container QA masih berjalan (no-cleanup aktif)
  echo       Stop manual: docker compose -f %COMPOSE_FILE% down -v
)

endlocal
exit /b %TEST_EXIT%
