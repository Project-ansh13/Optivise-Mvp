#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

# Ensure venv exists
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate

# Tooling and deps
python -m pip install --upgrade pip setuptools wheel
if [ -f requirements.txt ]; then
  pip install -r requirements.txt
fi

# Choose port (default 5050)
PORT="${PORT:-5050}"
export PORT

echo "🔧 Starting Flask dev server on http://localhost:${PORT}"
python main.py
