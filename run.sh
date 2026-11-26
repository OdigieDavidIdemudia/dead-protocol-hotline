#!/usr/bin/env bash
# Dead Protocol Hotline — one command start (POSIX)
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
. .venv/bin/activate
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -e ".[dev]"

echo
echo "  DEAD PROTOCOL HOTLINE"
echo "  http://127.0.0.1:8000"
echo
exec python -m uvicorn hotline.main:app --reload --port 8000
