# ResQNet Live Network Control Centre

> **Real-time network monitoring, diagnostics, and experimentation for a healthcare emergency network — driven directly from Cisco Packet Tracer.**

ResQNet Live Control Centre is a full-stack web application that connects to a running Cisco Packet Tracer simulation via the Packet Tracer Multi-Protocol (PTMP) IPC interface. It provides a modern browser-based dashboard for monitoring, managing, and experimenting on the ResQNet healthcare network — a multi-hospital, OSPF-routed WAN with VLAN segmentation, DHCP, DNS, ACLs, and redundant backup links.

---

## Architecture Overview

```
┌────────────────────────┐       ┌────────────────────────┐
│   React Frontend       │       │   Cisco Packet Tracer  │
│   (Vite + TypeScript   │ HTTP  │   (Simulation Engine)  │
│    + Tailwind CSS)     │◄─────►│                        │
│   localhost:5173       │       │   IPC Server :39000    │
└────────┬───────────────┘       └────────▲───────────────┘
         │ REST / SSE                     │ PTMP (TCP)
         ▼                                │
┌────────────────────────┐       ┌────────┴───────────────┐
│   FastAPI Backend      │       │   PTMP Bridge          │
│   (Python 3.10+)       │──────►│   (TCP Client)         │
│   localhost:8642       │       │   Port 39000           │
└────────────────────────┘       └────────────────────────┘
```

**Data Flow:** User → React Frontend → FastAPI REST API → PTMP Bridge → Packet Tracer IPC → Cisco device CLIs

---

## Quick Start

```bash
# 1. Install all dependencies
cd resqnet-live-control && bash install.sh

# 2. Open Packet Tracer and load the topology
#    File → Open → resqnet_v6.pkt

# 3. Enable IPC in Packet Tracer
#    Extensions → IPC → check "Enable IPC" → set port 39000

# 4. Start the application
bash start.sh

# 5. Open the dashboard
#    http://localhost:5173
```

> **Offline Mode:** If Packet Tracer is not available, the application starts in Offline mode with simulated data for demonstration purposes.

---

## Features

### Live Network Control
- **Real-time Topology View** — Visual map of the entire ResQNet network with device status indicators
- **CLI Console** — Send Cisco IOS commands directly to any device (R-CORE, R-H1, R-H2, R-H3, R-CTRL, R-AMB, switches)
- **Interface Control** — Bring interfaces up/down with one click to simulate link failures

### Diagnostics & Monitoring
- **Connectivity Testing** — Automated ping matrix across all network segments
- **DHCP Verification** — Confirm dynamic address allocation on all hospital VLANs
- **DNS Resolution** — Test www.resqnet.local name resolution from SRV-PORTAL (10.10.0.66)
- **HTTP Reachability** — Verify web portal access from every segment
- **ACL Auditing** — Validate permitted and denied traffic flows per security policy

### OSPF & Routing Intelligence
- **OSPF Neighbor Table** — Live neighbor adjacency status for all 7 expected pairs
- **Routing Table Viewer** — Full routing tables from every router
- **Convergence Monitoring** — Measure OSPF reconvergence time after link failures
- **Backup Path Verification** — Confirm traffic reroutes via H1–H2 (172.16.0.20/30) and H3–CTRL (172.16.0.24/30) backup links

### Automated Experiments (E1–E7)
| ID | Experiment | Description |
|----|-----------|-------------|
| E1 | Baseline Connectivity | All-to-all reachability verification across every VLAN and WAN link |
| E2 | H1 Primary Link Failure | Shut CORE–H1 (172.16.0.4/30), verify OSPF reroute via H1–H2 backup |
| E3 | H3 Primary Link Failure | Shut CORE–H3 (172.16.0.12/30), verify OSPF reroute via H3–CTRL backup |
| E4 | Dual Failure | H1 + H3 primaries down simultaneously, verify both backup paths |
| E5 | OSPF Convergence Timing | Compare default timers vs tuned (hello=1s, dead=4s) |
| E6 | ACL Security Verification | Test permitted vs denied flows against security policy |
| E7 | Static Routing Comparison | Remove OSPF, apply static routes, compare reachability and failover |

### Reporting & Logging
- **Event Log** — Timestamped record of every action and result
- **PDF/JSON Export** — Generate professional experiment reports
- **Safety System** — Confirmation prompts for destructive operations, automatic rollback

---

## Directory Structure

```
resqnet-live-control/
├── README.md                     # This file
├── LICENSE                       # MIT License
├── install.sh                    # One-command installation
├── start.sh                      # Start backend + frontend
├── stop.sh                       # Stop all services
├── requirements.txt              # Python dependencies
│
├── backend/                      # FastAPI backend server
│   ├── app/
│   │   ├── main.py               # Application entry point
│   │   ├── api/                   # REST API route handlers
│   │   │   ├── devices.py         # Device listing and status
│   │   │   ├── cli.py             # CLI command execution
│   │   │   ├── diagnostics.py     # Ping, DHCP, DNS, HTTP tests
│   │   │   ├── ospf.py            # OSPF neighbor/routing queries
│   │   │   ├── experiments.py     # Experiment orchestration
│   │   │   └── events.py          # SSE event stream
│   │   ├── bridge/                # PTMP bridge module
│   │   │   ├── ptmp_client.py     # TCP connection to PT IPC
│   │   │   └── command_runner.py  # CLI command abstraction
│   │   ├── models/                # Pydantic data models
│   │   ├── services/              # Business logic layer
│   │   └── config.py              # Application configuration
│   └── tests/                     # pytest test suite
│
├── frontend/                     # React + Vite frontend
│   ├── src/
│   │   ├── App.tsx                # Root component with routing
│   │   ├── pages/                 # Page components
│   │   │   ├── Overview.tsx       # Dashboard overview
│   │   │   ├── Topology.tsx       # Network topology map
│   │   │   ├── CliConsole.tsx     # CLI terminal interface
│   │   │   ├── Diagnostics.tsx    # Diagnostic test runner
│   │   │   ├── OspfRouting.tsx    # OSPF & routing display
│   │   │   ├── Experiments.tsx    # Experiment runner
│   │   │   ├── EventLog.tsx       # Event history viewer
│   │   │   ├── Reports.tsx        # Report generation
│   │   │   └── Settings.tsx       # Configuration panel
│   │   ├── components/            # Reusable UI components
│   │   ├── hooks/                 # Custom React hooks
│   │   ├── services/              # API client and SSE
│   │   └── types/                 # TypeScript type definitions
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
│
├── bridge/                       # PTMP bridge resources
│   └── resqnet-control.pta       # PT app signature file
│
└── docs/                         # Documentation
    ├── INSTALLATION.md            # Detailed installation guide
    ├── USER_GUIDE.md              # End-user documentation
    ├── ARCHITECTURE.md            # Technical architecture
    ├── DEMO_SCRIPT.md             # Professor demo walkthrough
    ├── TESTING.md                 # Testing guide
    ├── TROUBLESHOOTING.md         # Common issues & fixes
    └── PACKET_TRACER_INTEGRATION_FEASIBILITY.md
```

---

## Network Topology Summary

The ResQNet network connects **three hospitals**, a **central control centre**, and an **ambulance dispatch centre** through a star topology centred on R-CORE (Catalyst 3560 multilayer switch/router).

| Site | Router | Switch | VLANs | LAN Subnets |
|------|--------|--------|-------|-------------|
| Control Centre | R-CTRL (2911) | SW-CTRL (2960) | 10, 20 | 10.10.0.0/26, 10.10.0.64/26 |
| Hospital 1 | R-H1 (2911) | SW-H1 (2960) | 110, 120, 130, 140 | 10.1.0.0/26, .64/26, .128/26, .192/26 |
| Hospital 2 | R-H2 (2911) | SW-H2 (2960) | 110, 120, 130, 140 | 10.2.0.0/26, .64/26, .128/26, .192/26 |
| Hospital 3 | R-H3 (2911) | SW-H3 (2960) | 110, 120, 130, 140 | 10.3.0.0/26, .64/26, .128/26, .192/26 |
| Ambulance | R-AMB (2911) | SW-AMB (2960) | 10, 20 | 10.20.0.0/26, 10.20.0.64/26 |

**Servers:** SRV-PORTAL (10.10.0.66, Web + DNS), SRV-DHCP (10.10.0.67, DHCP)

**Routing:** OSPF Area 0 with backup links — H1↔H2 (172.16.0.20/30, cost 50) and H3↔CTRL (172.16.0.24/30, cost 50)

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 18, Vite, TypeScript, Tailwind CSS | Interactive dashboard UI |
| Backend | Python 3.10+, FastAPI, Uvicorn | REST API and business logic |
| Bridge | PTMP TCP client (Python) | Cisco Packet Tracer IPC integration |
| Simulation | Cisco Packet Tracer 8.x / 9.x | Network simulation engine |
| Transport | REST, SSE (Server-Sent Events) | Frontend ↔ Backend communication |
| Protocol | PTMP (TCP port 39000) | Backend ↔ Packet Tracer communication |

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit changes (`git commit -m 'Add my feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

**Copyright (c) 2026 ResQNet Team**
