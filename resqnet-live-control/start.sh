#!/bin/bash
set -e
cd "$(dirname "$0")"
echo "=== Starting ResQNet Live Control Centre ==="

# Start backend
echo "[1/2] Starting backend server..."
source .venv/bin/activate
cd backend
uvicorn app.main:app --host 127.0.0.1 --port 8642 &
BACKEND_PID=$!
echo "  Backend PID: $BACKEND_PID"
cd ..

# Start frontend dev server
echo "[2/2] Starting frontend dev server..."
cd frontend
npx vite --host 127.0.0.1 --port 5173 &
FRONTEND_PID=$!
echo "  Frontend PID: $FRONTEND_PID"
cd ..

echo ""
echo "=== ResQNet Live Control Centre is running ==="
echo "  Frontend: http://127.0.0.1:5173"
echo "  Backend:  http://127.0.0.1:8642"
echo ""
echo "Press Ctrl+C to stop"

# Save PIDs
echo "$BACKEND_PID" > .backend.pid
echo "$FRONTEND_PID" > .frontend.pid

# Wait and cleanup
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; rm -f .backend.pid .frontend.pid; echo 'Stopped.'" EXIT
wait
