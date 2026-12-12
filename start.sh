#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[[ -x "$ROOT/backend/.venv/bin/uvicorn" ]] || { echo "Run ./install.sh first"; exit 1; }
mkdir -p "$ROOT/data" "$ROOT/logs"
(cd "$ROOT/backend"; nohup .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 > "$ROOT/logs/backend.log" 2>&1 & echo $! > "$ROOT/backend.pid")
(cd "$ROOT/frontend"; nohup npm run dev -- --host 127.0.0.1 > "$ROOT/logs/frontend.log" 2>&1 & echo $! > "$ROOT/frontend.pid")
echo "React: http://127.0.0.1:5173 | API: http://127.0.0.1:8000/docs"
