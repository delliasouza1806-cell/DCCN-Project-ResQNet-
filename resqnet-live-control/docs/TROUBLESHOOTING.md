# Troubleshooting

## Cannot connect to Packet Tracer (port 39000)
- Ensure Packet Tracer is running and a `.pkt` file is open.
- Check **Extensions -> IPC -> Configure Apps** and verify IPC is listening on port `39000`.
- Run `python3 scripts/test_bridge.py` to diagnose TCP connectivity.
- Note: The application remains fully usable in **Offline / Demo Mode** even when PT is closed.

## Frontend fails to reach backend API
- Confirm backend is running on `http://127.0.0.1:8642/api/health`.
- Confirm Vite dev server is running on `http://127.0.0.1:5173` (which proxies `/api` to `8642`).

