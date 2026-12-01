#!/bin/bash
set -e
echo "=== ResQNet Live Control Centre — Installation ==="
echo ""

# Check Python
python3 --version || { echo "ERROR: Python 3 not found"; exit 1; }

# Check Node
node --version || { echo "ERROR: Node.js not found"; exit 1; }

# Backend setup
echo "[1/3] Setting up Python backend..."
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
pip install --quiet -r requirements.txt
echo "  ✓ Backend dependencies installed"

# Frontend setup
echo "[2/3] Setting up React frontend..."
cd frontend
npm install --silent
echo "  ✓ Frontend dependencies installed"

# Build frontend
echo "[3/3] Building frontend..."
npm run build
echo "  ✓ Frontend built"

cd ..
echo ""
echo "=== Installation complete ==="
echo "Run: bash start.sh"
