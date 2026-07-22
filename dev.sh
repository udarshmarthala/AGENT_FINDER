#!/usr/bin/env bash
# Start FastAPI backend + Vite frontend in parallel
set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "▶ Starting FastAPI on :8000"
cd "$ROOT" && uvicorn backend.main:app --reload --port 8000 &
BACKEND_PID=$!

echo "▶ Starting Vite on :5173"
cd "$ROOT/frontend" && npm run dev &
FRONTEND_PID=$!

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
