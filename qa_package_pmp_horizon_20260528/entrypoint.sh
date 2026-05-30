#!/bin/sh
# ─────────────────────────────────────────────────────────────────
#  entrypoint.sh — QA Runner entrypoint
#  Install backend requirements dari /backend sebelum jalankan pytest
# ─────────────────────────────────────────────────────────────────
set -e

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║   PMP Horizon QA Runner — 20260528           ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# Install backend requirements (dari /backend yang di-mount)
if [ -f /backend/requirements.txt ]; then
    echo "📦 Installing backend requirements..."
    pip install -r /backend/requirements.txt -q --no-cache-dir
    echo "✅ Backend requirements installed"
else
    echo "⚠️  /backend/requirements.txt not found — pastikan volume terpasang"
fi

# Install test requirements
if [ -f /qa/requirements-test.txt ]; then
    echo "📦 Installing test requirements..."
    pip install -r /qa/requirements-test.txt -q --no-cache-dir
    echo "✅ Test requirements installed"
fi

# Buat direktori reports
mkdir -p /qa/reports

echo ""
echo "🚀 Starting QA test suite..."
echo "DATABASE_URL: ${DATABASE_URL:-NOT SET}"
echo "PYTHONPATH: ${PYTHONPATH}"
echo ""

# Jalankan perintah yang diberikan (default: pytest)
exec "$@"
