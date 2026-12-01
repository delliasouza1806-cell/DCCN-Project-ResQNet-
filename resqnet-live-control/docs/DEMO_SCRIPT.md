# ResQNet Live Demonstration Script (7–10 Minutes)

## Pre-Demo Checklist
1. Verify `resqnet_v6.pkt` (OSPF) is open in Packet Tracer Realtime Mode (or run in Offline/Demo mode if PT IPC is unavailable).
2. Start the Control Centre: `bash start.sh` and open `http://127.0.0.1:5173`.

## Minute-by-Minute Flow
- **0:00 – 1:30 | Topology Overview (`Live Topology` page):**
  Explain the 6-router hub-and-spoke + backup topology (`R-CORE`, `R-CTRL`, `R-H1`, `R-H2`, `R-H3`, `R-AMB`), primary links (cost 1), and backup links (`H1–H2`, `H3–CTRL`, cost 50). Click `R-H1` to show the 4 segmented hospital VLANs (110 Admin, 120 Doctors, 130 Nurses, 140 Emergency).
- **1:30 – 3:00 | Services & Diagnostics (`Diagnostics` page):**
  Run DNS lookup for `www.resqnet.local` -> `10.10.0.66` (`SRV-PORTAL`) and HTTP verification (`http://www.resqnet.local`). Run a Ping test from `R-H1` to `10.10.0.66`.
- **3:00 – 4:30 | ACL Security (`CLI Console` & `Experiments` E6):**
  Show `show access-lists` on `R-H1` and run Experiment E6 to demonstrate permitted clinical traffic vs blocked Ambulance-to-Admin/Nurses traffic.
- **4:30 – 7:00 | OSPF Failover & Convergence (`Experiments` E2 & `OSPF & Routing`):**
  Run Experiment E2 (H1 Primary Link Failure) after confirming the safety modal. Highlight automatic `.pkt` backup, OSPF reroute via `H1–H2` backup, and restoration. Discuss E5 timer tuning (41.2s -> 4.3s) and E7 static routing comparison.
- **7:00 – 8:30 | Audit Trail & Reporting (`Event Log` & `Reports`):**
  Show the real-time SSE event log and export the session report in JSON/CSV.

