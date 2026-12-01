# Installation Guide

## Requirements
- Ubuntu 22.04+ (tested on Ubuntu 24.04.4 LTS)
- Python 3.10+
- Node.js 18+ and npm
- Cisco Packet Tracer 9.0.1 (optional — Offline/Demo mode works without PT)

## Automated Setup
```bash
cd resqnet-live-control
bash install.sh
```
This creates `.venv`, installs Python dependencies from `requirements.txt`, installs `frontend/node_modules`, and builds the production frontend bundle (`frontend/dist`).

## Running the Application
```bash
bash start.sh
```
- Frontend UI: `http://127.0.0.1:5173`
- Backend API: `http://127.0.0.1:8642`

To stop both servers:
```bash
bash stop.sh
```

