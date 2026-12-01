# System Architecture

```
+-----------------------+       HTTP/SSE        +------------------------+       PTMP (TCP 39000)       +----------------------+
|  React + Vite + TS    | <-------------------> |  FastAPI Backend       | <--------------------------> | Cisco Packet Tracer  |
|  (127.0.0.1:5173)     |   /api/* REST + SSE   |  (127.0.0.1:8642)      |   4-byte len + JSON + MD5    | (resqnet_v6.pkt)     |
+-----------------------+                       +------------------------+                              +----------------------+
                                                           |
                                                           +-- SafetyValidator (command allowlist)
                                                           +-- BackupService (.pkt snapshots)
                                                           +-- ScenarioEngine (E1-E7 state machine)
                                                           +-- EventBus (in-memory + SSE)
```

## Security & Safety Guarantees
- Binds strictly to `127.0.0.1` (localhost only).
- Destructive IOS commands (`reload`, `erase`, `delete`, `format`) are blocked by `SafetyValidator`.
- Disruptive operations (`shutdown`, `no router ospf`) require explicit user confirmation and trigger a `.pkt` backup via `BackupService`.
- Does not modify the existing Phase 5 dashboard (`../dashboard/`).

