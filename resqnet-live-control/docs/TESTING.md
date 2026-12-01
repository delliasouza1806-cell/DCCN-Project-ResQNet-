# Testing Guide

## Backend Unit & API Tests
```bash
cd resqnet-live-control
source .venv/bin/activate
PYTHONPATH=backend pytest backend/tests -v
```

## Bridge Probe (Requires Running Packet Tracer with IPC Enabled)
```bash
python3 scripts/test_bridge.py
```

## Frontend Type-Check & Production Build
```bash
cd frontend
npm run build
```

