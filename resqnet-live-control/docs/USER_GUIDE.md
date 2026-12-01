# User Guide — ResQNet Live Network Control Centre

## Operating Modes
- **Offline / Demo Mode (Default on startup):** Uses the verified ResQNet topology (`R-CORE`, `R-CTRL`, `R-H1`, `R-H2`, `R-H3`, `R-AMB`, switches, servers, 16 VLANs) and clearly labels simulated outputs.
- **Live Mode:** Connects via PTMP TCP `127.0.0.1:39000` to Cisco Packet Tracer.

## Pages
1. **Overview:** KPI summary, hospital VLAN summaries, quick actions, and live event feed.
2. **Live Topology:** Interactive SVG map of all 6 routers, 7 WAN links (primary solid cyan, backup dashed amber), and servers. Click any node to inspect interfaces and VLANs.
3. **CLI Console:** Execute safety-validated Cisco IOS commands with preset buttons and color-coded safety classification.
4. **Diagnostics:** Run ICMP Ping, DNS (`www.resqnet.local`), HTTP (`http://www.resqnet.local`), and inspect routing tables and interfaces.
5. **OSPF & Routing:** View OSPF Area 0 neighbor adjacencies and E5/E7 comparison metrics.
6. **Experiments:** Run E1–E7 scenarios with confirmation modals and automatic `.pkt` backups for disruptive tests.
7. **Event Log:** Real-time SSE stream with severity and category filters.
8. **Reports:** Export experiment results as JSON or CSV.
9. **Settings:** Configure PTMP host/port, `.pkt` path, and toggle Live/Offline mode.

