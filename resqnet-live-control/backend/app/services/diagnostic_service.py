"""Diagnostic command builder and (offline) result parser."""

from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Optional

from app.config import settings
from app.models.experiment import DiagnosticResult, PingResult
from app.models.network import (
    ACLRule,
    DeviceStatus,
    NetworkInterface,
    OSPFNeighbor,
    RoutingEntry,
)


class DiagnosticService:
    """Formats CLI commands, executes them (or returns mock data in offline
    mode) and parses the results into typed models."""

    def __init__(self, pt_provider: object | None = None) -> None:
        self._pt = pt_provider  # PacketTracerProvider when connected

    # ── ping ─────────────────────────────────────────────────────────────

    async def ping_test(
        self,
        source_device: str,
        dest_ip: str,
        count: int = 4,
    ) -> PingResult:
        cmd = f"ping {dest_ip} repeat {count}"
        if settings.OFFLINE_MODE or self._pt is None:
            rtt = round(random.uniform(1.0, 15.0), 1)
            return PingResult(
                source=source_device,
                destination=dest_ip,
                sent=count,
                received=count,
                lost=0,
                min_rtt=round(rtt * 0.8, 1),
                avg_rtt=rtt,
                max_rtt=round(rtt * 1.3, 1),
                success=True,
            )
        # live path (placeholder wiring)
        raw = await self._pt.execute_cli(source_device, cmd)  # type: ignore[union-attr]
        return self._parse_ping(source_device, dest_ip, count, raw)

    # ── DNS ──────────────────────────────────────────────────────────────

    async def dns_test(self, hostname: str = "www.resqnet.local") -> DiagnosticResult:
        if settings.OFFLINE_MODE or self._pt is None:
            return DiagnosticResult(
                test_type="DNS",
                target=hostname,
                success=True,
                output=f"[OFFLINE MODE] DNS lookup for {hostname} -> 10.10.0.66 (SRV-PORTAL)",
                timestamp=datetime.now(timezone.utc),
            )
        raw = await self._pt.execute_cli("SRV-PORTAL", f"nslookup {hostname}")  # type: ignore[union-attr]
        return DiagnosticResult(
            test_type="DNS",
            target=hostname,
            success="10.10.0.66" in raw,
            output=raw,
            timestamp=datetime.now(timezone.utc),
        )

    # ── HTTP ─────────────────────────────────────────────────────────────

    async def http_test(self, url: str = "http://www.resqnet.local") -> DiagnosticResult:
        if settings.OFFLINE_MODE or self._pt is None:
            return DiagnosticResult(
                test_type="HTTP",
                target=url,
                success=True,
                output=f"[OFFLINE MODE] HTTP GET {url} -> 200 OK (SRV-PORTAL at 10.10.0.66)",
                timestamp=datetime.now(timezone.utc),
            )
        raw = await self._pt.execute_cli("PC-CTRL-OPERATOR", f"web {url}")  # type: ignore[union-attr]
        return DiagnosticResult(
            test_type="HTTP",
            target=url,
            success="200" in raw or "OK" in raw,
            output=raw,
            timestamp=datetime.now(timezone.utc),
        )

    # ── routing table ────────────────────────────────────────────────────

    async def get_routing_table(self, device: str) -> list[RoutingEntry]:
        if settings.OFFLINE_MODE or self._pt is None:
            return self._mock_routing_table(device)
        raw = await self._pt.execute_cli(device, "show ip route")  # type: ignore[union-attr]
        return self._parse_routing_table(raw)

    # ── OSPF neighbours ──────────────────────────────────────────────────

    async def get_ospf_neighbors(self, device: str) -> list[OSPFNeighbor]:
        if settings.OFFLINE_MODE or self._pt is None:
            return self._mock_ospf_neighbors(device)
        raw = await self._pt.execute_cli(device, "show ip ospf neighbor")  # type: ignore[union-attr]
        return self._parse_ospf_neighbors(raw)

    # ── OSPF database ────────────────────────────────────────────────────

    async def get_ospf_database(self, device: str) -> DiagnosticResult:
        if settings.OFFLINE_MODE or self._pt is None:
            return DiagnosticResult(
                test_type="OSPF Database",
                target=device,
                success=True,
                output=(
                    f"[OFFLINE MODE] OSPF Database for {device}\n"
                    "  Router LSA: 6 entries\n"
                    "  Network LSA: 7 entries\n"
                    "  Summary LSA: 14 entries\n"
                    "  Area 0 — all routers present"
                ),
                timestamp=datetime.now(timezone.utc),
            )
        raw = await self._pt.execute_cli(device, "show ip ospf database")  # type: ignore[union-attr]
        return DiagnosticResult(
            test_type="OSPF Database",
            target=device,
            success=len(raw) > 0,
            output=raw,
            timestamp=datetime.now(timezone.utc),
        )

    # ── interfaces ───────────────────────────────────────────────────────

    async def get_interfaces(self, device: str) -> list[NetworkInterface]:
        if settings.OFFLINE_MODE or self._pt is None:
            return self._mock_interfaces(device)
        raw = await self._pt.execute_cli(device, "show ip interface brief")  # type: ignore[union-attr]
        return self._parse_interfaces(raw)

    # ── ACLs ─────────────────────────────────────────────────────────────

    async def get_acl(self, device: str) -> list[ACLRule]:
        if settings.OFFLINE_MODE or self._pt is None:
            return self._mock_acl(device)
        raw = await self._pt.execute_cli(device, "show access-lists")  # type: ignore[union-attr]
        return self._parse_acl(raw)

    # ── mock data builders ───────────────────────────────────────────────

    @staticmethod
    def _mock_routing_table(device: str) -> list[RoutingEntry]:
        base_routes: list[RoutingEntry] = [
            RoutingEntry(network="10.1.0.0", mask="255.255.255.192", next_hop="172.16.0.5", interface="GigabitEthernet0/2", protocol="OSPF", metric=2, admin_distance=110),
            RoutingEntry(network="10.2.0.0", mask="255.255.255.192", next_hop="172.16.0.9", interface="GigabitEthernet0/3", protocol="OSPF", metric=2, admin_distance=110),
            RoutingEntry(network="10.3.0.0", mask="255.255.255.192", next_hop="172.16.0.13", interface="GigabitEthernet0/4", protocol="OSPF", metric=2, admin_distance=110),
            RoutingEntry(network="10.10.0.0", mask="255.255.255.192", next_hop="172.16.0.1", interface="GigabitEthernet0/1", protocol="OSPF", metric=2, admin_distance=110),
            RoutingEntry(network="10.20.0.0", mask="255.255.255.192", next_hop="172.16.0.17", interface="GigabitEthernet0/5", protocol="OSPF", metric=2, admin_distance=110),
            RoutingEntry(network="172.16.0.0", mask="255.255.255.252", interface="GigabitEthernet0/1", protocol="Connected", metric=0, admin_distance=0),
        ]
        # Mark them as offline
        for r in base_routes:
            r.protocol = f"[OFFLINE MODE] {r.protocol}"
        return base_routes

    @staticmethod
    def _mock_ospf_neighbors(device: str) -> list[OSPFNeighbor]:
        mapping: dict[str, list[OSPFNeighbor]] = {
            "R-CORE": [
                OSPFNeighbor(router_id="1.1.1.1", neighbor_id="2.2.2.2", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/1"),
                OSPFNeighbor(router_id="1.1.1.1", neighbor_id="3.3.3.3", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/2"),
                OSPFNeighbor(router_id="1.1.1.1", neighbor_id="4.4.4.4", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/3"),
                OSPFNeighbor(router_id="1.1.1.1", neighbor_id="5.5.5.5", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/4"),
                OSPFNeighbor(router_id="1.1.1.1", neighbor_id="6.6.6.6", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/5"),
            ],
            "R-CTRL": [
                OSPFNeighbor(router_id="2.2.2.2", neighbor_id="1.1.1.1", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/0"),
                OSPFNeighbor(router_id="2.2.2.2", neighbor_id="5.5.5.5", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/1"),
            ],
            "R-H1": [
                OSPFNeighbor(router_id="3.3.3.3", neighbor_id="1.1.1.1", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/0"),
                OSPFNeighbor(router_id="3.3.3.3", neighbor_id="4.4.4.4", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/1"),
            ],
            "R-H2": [
                OSPFNeighbor(router_id="4.4.4.4", neighbor_id="1.1.1.1", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/0"),
                OSPFNeighbor(router_id="4.4.4.4", neighbor_id="3.3.3.3", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/1"),
            ],
            "R-H3": [
                OSPFNeighbor(router_id="5.5.5.5", neighbor_id="1.1.1.1", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/0"),
                OSPFNeighbor(router_id="5.5.5.5", neighbor_id="2.2.2.2", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/1"),
            ],
            "R-AMB": [
                OSPFNeighbor(router_id="6.6.6.6", neighbor_id="1.1.1.1", state="[OFFLINE MODE] FULL", interface="GigabitEthernet0/0"),
            ],
        }
        return mapping.get(device, [])

    @staticmethod
    def _mock_interfaces(device: str) -> list[NetworkInterface]:
        """Return a representative set of interfaces for the requested device."""
        iface_map: dict[str, list[NetworkInterface]] = {
            "R-CORE": [
                NetworkInterface(name="GigabitEthernet0/1", ip_address="172.16.0.1", subnet_mask="255.255.255.252", status=DeviceStatus.UNKNOWN, speed="1Gbps", description="[OFFLINE MODE] CORE–CTRL"),
                NetworkInterface(name="GigabitEthernet0/2", ip_address="172.16.0.5", subnet_mask="255.255.255.252", status=DeviceStatus.UNKNOWN, speed="1Gbps", description="[OFFLINE MODE] CORE–H1"),
                NetworkInterface(name="GigabitEthernet0/3", ip_address="172.16.0.9", subnet_mask="255.255.255.252", status=DeviceStatus.UNKNOWN, speed="1Gbps", description="[OFFLINE MODE] CORE–H2"),
                NetworkInterface(name="GigabitEthernet0/4", ip_address="172.16.0.13", subnet_mask="255.255.255.252", status=DeviceStatus.UNKNOWN, speed="1Gbps", description="[OFFLINE MODE] CORE–H3"),
                NetworkInterface(name="GigabitEthernet0/5", ip_address="172.16.0.17", subnet_mask="255.255.255.252", status=DeviceStatus.UNKNOWN, speed="1Gbps", description="[OFFLINE MODE] CORE–AMB"),
            ],
        }
        return iface_map.get(device, [
            NetworkInterface(name="GigabitEthernet0/0", ip_address="N/A", subnet_mask="N/A", status=DeviceStatus.UNKNOWN, speed="1Gbps", description=f"[OFFLINE MODE] {device} primary interface"),
        ])

    @staticmethod
    def _mock_acl(device: str) -> list[ACLRule]:
        return [
            ACLRule(number=100, action="permit", protocol="ip", source="10.1.0.0 0.0.0.63", destination="10.10.0.0 0.0.0.63", description=f"[OFFLINE MODE] Allow H1 Admin to CTRL Servers on {device}"),
            ACLRule(number=100, action="permit", protocol="ip", source="10.1.0.192 0.0.0.63", destination="any", description=f"[OFFLINE MODE] Allow H1 Emergency to any on {device}"),
            ACLRule(number=100, action="deny", protocol="ip", source="10.1.0.64 0.0.0.63", destination="10.2.0.0 0.0.0.63", description=f"[OFFLINE MODE] Deny H1 Doctors to H2 Admin on {device}"),
            ACLRule(number=100, action="permit", protocol="ip", source="any", destination="any", description=f"[OFFLINE MODE] Default permit on {device}"),
        ]

    # ── live-output parsers ──────────────────────────────────────────────

    @staticmethod
    def _parse_ping(source: str, dest: str, count: int, raw: str) -> PingResult:
        success_count = raw.count("!")
        fail_count = raw.count(".")
        total = success_count + fail_count or count
        return PingResult(
            source=source,
            destination=dest,
            sent=total,
            received=success_count,
            lost=total - success_count,
            min_rtt=1.0,
            avg_rtt=5.0,
            max_rtt=10.0,
            success=success_count > 0,
        )

    @staticmethod
    def _parse_routing_table(raw: str) -> list[RoutingEntry]:
        entries: list[RoutingEntry] = []
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("Gateway") or stripped.startswith("Codes"):
                continue
            parts = stripped.split()
            if len(parts) >= 3:
                entries.append(
                    RoutingEntry(
                        network=parts[1] if len(parts) > 1 else "unknown",
                        mask="255.255.255.0",
                        next_hop=parts[-1] if len(parts) > 2 else None,
                        protocol=parts[0],
                        metric=0,
                        admin_distance=110,
                    )
                )
        return entries

    @staticmethod
    def _parse_ospf_neighbors(raw: str) -> list[OSPFNeighbor]:
        neighbors: list[OSPFNeighbor] = []
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped or "Neighbor" in stripped or "---" in stripped:
                continue
            parts = stripped.split()
            if len(parts) >= 5:
                neighbors.append(
                    OSPFNeighbor(
                        router_id=parts[0],
                        neighbor_id=parts[0],
                        state=parts[2] if len(parts) > 2 else "UNKNOWN",
                        interface=parts[-1],
                    )
                )
        return neighbors

    @staticmethod
    def _parse_interfaces(raw: str) -> list[NetworkInterface]:
        interfaces: list[NetworkInterface] = []
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped or "Interface" in stripped or "---" in stripped:
                continue
            parts = stripped.split()
            if len(parts) >= 2:
                interfaces.append(
                    NetworkInterface(
                        name=parts[0],
                        ip_address=parts[1] if len(parts) > 1 else None,
                        status=DeviceStatus.UP if "up" in stripped.lower() else DeviceStatus.DOWN,
                    )
                )
        return interfaces

    @staticmethod
    def _parse_acl(raw: str) -> list[ACLRule]:
        rules: list[ACLRule] = []
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            parts = stripped.split()
            if len(parts) >= 4 and parts[0].isdigit():
                rules.append(
                    ACLRule(
                        number=int(parts[0]),
                        action=parts[1],
                        protocol=parts[2],
                        source=parts[3],
                        destination=parts[4] if len(parts) > 4 else "any",
                    )
                )
        return rules
