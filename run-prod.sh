#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

# Ensure venv exists
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate

# Deps (and gunicorn)
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
python -m pip install "gunicorn==21.2.0" >/dev/null 2>&1 || true

PORT="${PORT:-5050}"
BIND="127.0.0.1:${PORT}"

echo "🚀 Starting Gunicorn on http://${BIND}"
python -m gunicorn --workers 2 --threads 1 --timeout 120 --bind "${BIND}" main:app
