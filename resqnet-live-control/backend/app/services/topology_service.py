"""Topology service — provides the full ResQNet network graph."""

from __future__ import annotations

from typing import Optional

from app.models.network import (
    ACLRule,
    DeviceStatus,
    DeviceType,
    LinkStatus,
    LinkType,
    NetworkDevice,
    NetworkInterface,
    NetworkLink,
    NetworkTopology,
    OSPFNeighbor,
    VLANInfo,
)


def _iface(
    name: str,
    ip: str | None = None,
    mask: str = "255.255.255.252",
    desc: str = "",
    cost: int | None = None,
) -> NetworkInterface:
    return NetworkInterface(
        name=name,
        ip_address=ip,
        subnet_mask=mask,
        status=DeviceStatus.UNKNOWN,
        speed="1Gbps",
        description=desc,
        ospf_cost=cost,
    )


class TopologyService:
    """Builds and caches the full ResQNet topology."""

    def __init__(self) -> None:
        self._topology: NetworkTopology | None = None

    # ── public API ───────────────────────────────────────────────────────

    def get_topology(self, live_data: Optional[dict] = None) -> NetworkTopology:
        topo = self._build_known_topology()
        if live_data:
            topo = self._merge_live_data(topo, live_data)
        return topo

    def get_device(self, name: str) -> NetworkDevice | None:
        topo = self.get_topology()
        for d in topo.devices:
            if d.name.lower() == name.lower():
                return d
        return None

    def get_link(self, link_id: str) -> NetworkLink | None:
        topo = self.get_topology()
        for lnk in topo.links:
            if lnk.id == link_id:
                return lnk
        return None

    # ── private builders ─────────────────────────────────────────────────

    def _build_known_topology(self) -> NetworkTopology:
        if self._topology is not None:
            return self._topology

        devices = self._build_devices()
        links = self._build_links()
        ospf_neighbors = self._build_ospf_neighbors()
        vlans = self._build_vlans()

        self._topology = NetworkTopology(
            devices=devices,
            links=links,
            ospf_neighbors=ospf_neighbors,
            vlans=vlans,
        )
        return self._topology

    # ── devices ──────────────────────────────────────────────────────────

    def _build_devices(self) -> list[NetworkDevice]:  # noqa: C901 — data builder
        devices: list[NetworkDevice] = []

        # R-CORE  (Catalyst 3560, central multilayer switch/router)
        devices.append(
            NetworkDevice(
                name="R-CORE",
                device_type=DeviceType.ROUTER,
                model="Catalyst 3560",
                ip_addresses=[
                    "172.16.0.1", "172.16.0.5", "172.16.0.9",
                    "172.16.0.13", "172.16.0.17",
                ],
                interfaces=[
                    _iface("GigabitEthernet0/1", "172.16.0.1", desc="CORE–CTRL", cost=1),
                    _iface("GigabitEthernet0/2", "172.16.0.5", desc="CORE–H1", cost=1),
                    _iface("GigabitEthernet0/3", "172.16.0.9", desc="CORE–H2", cost=1),
                    _iface("GigabitEthernet0/4", "172.16.0.13", desc="CORE–H3", cost=1),
                    _iface("GigabitEthernet0/5", "172.16.0.17", desc="CORE–AMB", cost=1),
                ],
                status=DeviceStatus.UNKNOWN,
            )
        )

        # R-CTRL  (2911)
        devices.append(
            NetworkDevice(
                name="R-CTRL",
                device_type=DeviceType.ROUTER,
                model="2911",
                ip_addresses=["172.16.0.2", "172.16.0.26", "10.10.0.1", "10.10.0.65"],
                interfaces=[
                    _iface("GigabitEthernet0/0", "172.16.0.2", desc="CTRL–CORE", cost=1),
                    _iface("GigabitEthernet0/1", "172.16.0.26", desc="CTRL–H3 backup", cost=50),
                    _iface("GigabitEthernet0/0.10", "10.10.0.1", mask="255.255.255.192", desc="CTRL VLAN 10"),
                    _iface("GigabitEthernet0/0.20", "10.10.0.65", mask="255.255.255.192", desc="CTRL VLAN 20"),
                ],
                status=DeviceStatus.UNKNOWN,
            )
        )

        # R-H1  (2911)
        devices.append(
            NetworkDevice(
                name="R-H1",
                device_type=DeviceType.ROUTER,
                model="2911",
                ip_addresses=[
                    "172.16.0.6", "172.16.0.21",
                    "10.1.0.1", "10.1.0.65", "10.1.0.129", "10.1.0.193",
                ],
                interfaces=[
                    _iface("GigabitEthernet0/0", "172.16.0.6", desc="H1–CORE", cost=1),
                    _iface("GigabitEthernet0/1", "172.16.0.21", desc="H1–H2 backup", cost=50),
                    _iface("GigabitEthernet0/0.110", "10.1.0.1", mask="255.255.255.192", desc="H1 VLAN 110 Admin"),
                    _iface("GigabitEthernet0/0.120", "10.1.0.65", mask="255.255.255.192", desc="H1 VLAN 120 Doctors"),
                    _iface("GigabitEthernet0/0.130", "10.1.0.129", mask="255.255.255.192", desc="H1 VLAN 130 Nurses"),
                    _iface("GigabitEthernet0/0.140", "10.1.0.193", mask="255.255.255.192", desc="H1 VLAN 140 Emergency"),
                ],
                status=DeviceStatus.UNKNOWN,
            )
        )

        # R-H2  (2911)
        devices.append(
            NetworkDevice(
                name="R-H2",
                device_type=DeviceType.ROUTER,
                model="2911",
                ip_addresses=[
                    "172.16.0.10", "172.16.0.22",
                    "10.2.0.1", "10.2.0.65", "10.2.0.129", "10.2.0.193",
                ],
                interfaces=[
                    _iface("GigabitEthernet0/0", "172.16.0.10", desc="H2–CORE", cost=1),
                    _iface("GigabitEthernet0/1", "172.16.0.22", desc="H2–H1 backup", cost=50),
                    _iface("GigabitEthernet0/0.110", "10.2.0.1", mask="255.255.255.192", desc="H2 VLAN 110 Admin"),
                    _iface("GigabitEthernet0/0.120", "10.2.0.65", mask="255.255.255.192", desc="H2 VLAN 120 Doctors"),
                    _iface("GigabitEthernet0/0.130", "10.2.0.129", mask="255.255.255.192", desc="H2 VLAN 130 Nurses"),
                    _iface("GigabitEthernet0/0.140", "10.2.0.193", mask="255.255.255.192", desc="H2 VLAN 140 Emergency"),
                ],
                status=DeviceStatus.UNKNOWN,
            )
        )

        # R-H3  (2911)
        devices.append(
            NetworkDevice(
                name="R-H3",
                device_type=DeviceType.ROUTER,
                model="2911",
                ip_addresses=[
                    "172.16.0.14", "172.16.0.25",
                    "10.3.0.1", "10.3.0.65", "10.3.0.129", "10.3.0.193",
                ],
                interfaces=[
                    _iface("GigabitEthernet0/0", "172.16.0.14", desc="H3–CORE", cost=1),
                    _iface("GigabitEthernet0/1", "172.16.0.25", desc="H3–CTRL backup", cost=50),
                    _iface("GigabitEthernet0/0.110", "10.3.0.1", mask="255.255.255.192", desc="H3 VLAN 110 Admin"),
                    _iface("GigabitEthernet0/0.120", "10.3.0.65", mask="255.255.255.192", desc="H3 VLAN 120 Doctors"),
                    _iface("GigabitEthernet0/0.130", "10.3.0.129", mask="255.255.255.192", desc="H3 VLAN 130 Nurses"),
                    _iface("GigabitEthernet0/0.140", "10.3.0.193", mask="255.255.255.192", desc="H3 VLAN 140 Emergency"),
                ],
                status=DeviceStatus.UNKNOWN,
            )
        )

        # R-AMB  (2911)
        devices.append(
            NetworkDevice(
                name="R-AMB",
                device_type=DeviceType.ROUTER,
                model="2911",
                ip_addresses=["172.16.0.18", "10.20.0.1", "10.20.0.65"],
                interfaces=[
                    _iface("GigabitEthernet0/0", "172.16.0.18", desc="AMB–CORE", cost=1),
                    _iface("GigabitEthernet0/0.10", "10.20.0.1", mask="255.255.255.192", desc="AMB VLAN 10"),
                    _iface("GigabitEthernet0/0.20", "10.20.0.65", mask="255.255.255.192", desc="AMB VLAN 20"),
                ],
                status=DeviceStatus.UNKNOWN,
            )
        )

        # Switches
        for sw_name in ["SW-CTRL", "SW-H1", "SW-H2", "SW-H3", "SW-AMB"]:
            devices.append(
                NetworkDevice(
                    name=sw_name,
                    device_type=DeviceType.SWITCH,
                    model="2960-24TT",
                    ip_addresses=[],
                    interfaces=[
                        _iface("FastEthernet0/1", desc=f"{sw_name} uplink"),
                    ],
                    status=DeviceStatus.UNKNOWN,
                )
            )

        # Servers
        devices.append(
            NetworkDevice(
                name="SRV-PORTAL",
                device_type=DeviceType.SERVER,
                model="Server-PT",
                ip_addresses=["10.10.0.66"],
                interfaces=[
                    _iface("FastEthernet0", "10.10.0.66", mask="255.255.255.192", desc="Web+DNS Server"),
                ],
                status=DeviceStatus.UNKNOWN,
            )
        )
        devices.append(
            NetworkDevice(
                name="SRV-DHCP",
                device_type=DeviceType.SERVER,
                model="Server-PT",
                ip_addresses=["10.10.0.67"],
                interfaces=[
                    _iface("FastEthernet0", "10.10.0.67", mask="255.255.255.192", desc="DHCP Server"),
                ],
                status=DeviceStatus.UNKNOWN,
            )
        )

        # PCs — Hospital 1
        for label, vlan_desc, ip_hint in [
            ("PC-H1-ADMIN", "H1 Admin", "10.1.0.0/26"),
            ("PC-H1-DOC", "H1 Doctors", "10.1.0.64/26"),
            ("PC-H1-NURSE", "H1 Nurses", "10.1.0.128/26"),
            ("PC-H1-ER", "H1 Emergency", "10.1.0.192/26"),
        ]:
            devices.append(
                NetworkDevice(
                    name=label,
                    device_type=DeviceType.PC,
                    model="PC-PT",
                    ip_addresses=[],
                    interfaces=[_iface("FastEthernet0", desc=f"{vlan_desc} ({ip_hint})")],
                    status=DeviceStatus.UNKNOWN,
                )
            )

        # PCs — Hospital 2
        for label, vlan_desc, ip_hint in [
            ("PC-H2-ADMIN", "H2 Admin", "10.2.0.0/26"),
            ("PC-H2-DOC", "H2 Doctors", "10.2.0.64/26"),
            ("PC-H2-NURSE", "H2 Nurses", "10.2.0.128/26"),
            ("PC-H2-ER", "H2 Emergency", "10.2.0.192/26"),
        ]:
            devices.append(
                NetworkDevice(
                    name=label,
                    device_type=DeviceType.PC,
                    model="PC-PT",
                    ip_addresses=[],
                    interfaces=[_iface("FastEthernet0", desc=f"{vlan_desc} ({ip_hint})")],
                    status=DeviceStatus.UNKNOWN,
                )
            )

        # PCs — Hospital 3
        for label, vlan_desc, ip_hint in [
            ("PC-H3-ADMIN", "H3 Admin", "10.3.0.0/26"),
            ("PC-H3-DOC", "H3 Doctors", "10.3.0.64/26"),
            ("PC-H3-NURSE", "H3 Nurses", "10.3.0.128/26"),
            ("PC-H3-ER", "H3 Emergency", "10.3.0.192/26"),
        ]:
            devices.append(
                NetworkDevice(
                    name=label,
                    device_type=DeviceType.PC,
                    model="PC-PT",
                    ip_addresses=[],
                    interfaces=[_iface("FastEthernet0", desc=f"{vlan_desc} ({ip_hint})")],
                    status=DeviceStatus.UNKNOWN,
                )
            )

        # PCs — Control Centre
        devices.append(
            NetworkDevice(
                name="PC-CTRL-OPERATOR",
                device_type=DeviceType.PC,
                model="PC-PT",
                ip_addresses=[],
                interfaces=[_iface("FastEthernet0", desc="CTRL Operator (10.10.0.0/26)")],
                status=DeviceStatus.UNKNOWN,
            )
        )
        devices.append(
            NetworkDevice(
                name="PC-CTRL-MONITOR",
                device_type=DeviceType.PC,
                model="PC-PT",
                ip_addresses=[],
                interfaces=[_iface("FastEthernet0", desc="CTRL Monitor (10.10.0.0/26)")],
                status=DeviceStatus.UNKNOWN,
            )
        )

        # PCs — Ambulance
        devices.append(
            NetworkDevice(
                name="PC-AMB-DISPATCH",
                device_type=DeviceType.PC,
                model="PC-PT",
                ip_addresses=[],
                interfaces=[_iface("FastEthernet0", desc="AMB Dispatch (10.20.0.0/26)")],
                status=DeviceStatus.UNKNOWN,
            )
        )
        devices.append(
            NetworkDevice(
                name="PC-AMB-UNIT",
                device_type=DeviceType.PC,
                model="PC-PT",
                ip_addresses=[],
                interfaces=[_iface("FastEthernet0", desc="AMB Unit (10.20.0.64/26)")],
                status=DeviceStatus.UNKNOWN,
            )
        )

        return devices

    # ── links ────────────────────────────────────────────────────────────

    def _build_links(self) -> list[NetworkLink]:
        return [
            # Primary WAN links
            NetworkLink(
                id="LINK-CORE-CTRL",
                source_device="R-CORE", source_interface="GigabitEthernet0/1",
                dest_device="R-CTRL", dest_interface="GigabitEthernet0/0",
                link_type=LinkType.PRIMARY, ospf_cost=1, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-CORE-H1",
                source_device="R-CORE", source_interface="GigabitEthernet0/2",
                dest_device="R-H1", dest_interface="GigabitEthernet0/0",
                link_type=LinkType.PRIMARY, ospf_cost=1, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-CORE-H2",
                source_device="R-CORE", source_interface="GigabitEthernet0/3",
                dest_device="R-H2", dest_interface="GigabitEthernet0/0",
                link_type=LinkType.PRIMARY, ospf_cost=1, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-CORE-H3",
                source_device="R-CORE", source_interface="GigabitEthernet0/4",
                dest_device="R-H3", dest_interface="GigabitEthernet0/0",
                link_type=LinkType.PRIMARY, ospf_cost=1, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-CORE-AMB",
                source_device="R-CORE", source_interface="GigabitEthernet0/5",
                dest_device="R-AMB", dest_interface="GigabitEthernet0/0",
                link_type=LinkType.PRIMARY, ospf_cost=1, status=LinkStatus.UNKNOWN,
            ),
            # Backup links
            NetworkLink(
                id="LINK-H1-H2-BACKUP",
                source_device="R-H1", source_interface="GigabitEthernet0/1",
                dest_device="R-H2", dest_interface="GigabitEthernet0/1",
                link_type=LinkType.BACKUP, ospf_cost=50, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-H3-CTRL-BACKUP",
                source_device="R-H3", source_interface="GigabitEthernet0/1",
                dest_device="R-CTRL", dest_interface="GigabitEthernet0/1",
                link_type=LinkType.BACKUP, ospf_cost=50, status=LinkStatus.UNKNOWN,
            ),
            # Switch uplinks
            NetworkLink(
                id="LINK-CTRL-SW",
                source_device="R-CTRL", source_interface="GigabitEthernet0/2",
                dest_device="SW-CTRL", dest_interface="FastEthernet0/1",
                link_type=LinkType.PRIMARY, ospf_cost=None, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-H1-SW",
                source_device="R-H1", source_interface="GigabitEthernet0/2",
                dest_device="SW-H1", dest_interface="FastEthernet0/1",
                link_type=LinkType.PRIMARY, ospf_cost=None, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-H2-SW",
                source_device="R-H2", source_interface="GigabitEthernet0/2",
                dest_device="SW-H2", dest_interface="FastEthernet0/1",
                link_type=LinkType.PRIMARY, ospf_cost=None, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-H3-SW",
                source_device="R-H3", source_interface="GigabitEthernet0/2",
                dest_device="SW-H3", dest_interface="FastEthernet0/1",
                link_type=LinkType.PRIMARY, ospf_cost=None, status=LinkStatus.UNKNOWN,
            ),
            NetworkLink(
                id="LINK-AMB-SW",
                source_device="R-AMB", source_interface="GigabitEthernet0/2",
                dest_device="SW-AMB", dest_interface="FastEthernet0/1",
                link_type=LinkType.PRIMARY, ospf_cost=None, status=LinkStatus.UNKNOWN,
            ),
        ]

    # ── OSPF neighbours ─────────────────────────────────────────────────

    def _build_ospf_neighbors(self) -> list[OSPFNeighbor]:
        return [
            OSPFNeighbor(router_id="1.1.1.1", neighbor_id="2.2.2.2", state="FULL", interface="GigabitEthernet0/1", priority=1, dead_time="00:00:40"),
            OSPFNeighbor(router_id="1.1.1.1", neighbor_id="3.3.3.3", state="FULL", interface="GigabitEthernet0/2", priority=1, dead_time="00:00:40"),
            OSPFNeighbor(router_id="1.1.1.1", neighbor_id="4.4.4.4", state="FULL", interface="GigabitEthernet0/3", priority=1, dead_time="00:00:40"),
            OSPFNeighbor(router_id="1.1.1.1", neighbor_id="5.5.5.5", state="FULL", interface="GigabitEthernet0/4", priority=1, dead_time="00:00:40"),
            OSPFNeighbor(router_id="1.1.1.1", neighbor_id="6.6.6.6", state="FULL", interface="GigabitEthernet0/5", priority=1, dead_time="00:00:40"),
            # Backup adjacencies
            OSPFNeighbor(router_id="3.3.3.3", neighbor_id="4.4.4.4", state="FULL", interface="GigabitEthernet0/1", priority=1, dead_time="00:00:40"),
            OSPFNeighbor(router_id="5.5.5.5", neighbor_id="2.2.2.2", state="FULL", interface="GigabitEthernet0/1", priority=1, dead_time="00:00:40"),
        ]

    # ── VLANs ────────────────────────────────────────────────────────────

    def _build_vlans(self) -> list[VLANInfo]:
        vlans: list[VLANInfo] = []

        # Hospital 1
        for vid, name, subnet, gw in [
            (110, "H1-Admin", "10.1.0.0/26", "10.1.0.1"),
            (120, "H1-Doctors", "10.1.0.64/26", "10.1.0.65"),
            (130, "H1-Nurses", "10.1.0.128/26", "10.1.0.129"),
            (140, "H1-Emergency", "10.1.0.192/26", "10.1.0.193"),
        ]:
            vlans.append(VLANInfo(id=vid, name=name, subnet=subnet, gateway=gw, associated_device="R-H1"))

        # Hospital 2
        for vid, name, subnet, gw in [
            (110, "H2-Admin", "10.2.0.0/26", "10.2.0.1"),
            (120, "H2-Doctors", "10.2.0.64/26", "10.2.0.65"),
            (130, "H2-Nurses", "10.2.0.128/26", "10.2.0.129"),
            (140, "H2-Emergency", "10.2.0.192/26", "10.2.0.193"),
        ]:
            vlans.append(VLANInfo(id=vid, name=name, subnet=subnet, gateway=gw, associated_device="R-H2"))

        # Hospital 3
        for vid, name, subnet, gw in [
            (110, "H3-Admin", "10.3.0.0/26", "10.3.0.1"),
            (120, "H3-Doctors", "10.3.0.64/26", "10.3.0.65"),
            (130, "H3-Nurses", "10.3.0.128/26", "10.3.0.129"),
            (140, "H3-Emergency", "10.3.0.192/26", "10.3.0.193"),
        ]:
            vlans.append(VLANInfo(id=vid, name=name, subnet=subnet, gateway=gw, associated_device="R-H3"))

        # Control Centre
        vlans.append(VLANInfo(id=10, name="CTRL-Servers", subnet="10.10.0.0/26", gateway="10.10.0.1", associated_device="R-CTRL"))
        vlans.append(VLANInfo(id=20, name="CTRL-Management", subnet="10.10.0.64/26", gateway="10.10.0.65", associated_device="R-CTRL"))

        # Ambulance
        vlans.append(VLANInfo(id=10, name="AMB-Operations", subnet="10.20.0.0/26", gateway="10.20.0.1", associated_device="R-AMB"))
        vlans.append(VLANInfo(id=20, name="AMB-Units", subnet="10.20.0.64/26", gateway="10.20.0.65", associated_device="R-AMB"))

        return vlans

    # ── live-data merge ──────────────────────────────────────────────────

    def _merge_live_data(self, topo: NetworkTopology, live_data: dict) -> NetworkTopology:
        """Overlay live status info onto the known topology."""
        device_status_map: dict[str, str] = live_data.get("device_status", {})
        link_status_map: dict[str, str] = live_data.get("link_status", {})

        for dev in topo.devices:
            if dev.name in device_status_map:
                try:
                    dev.status = DeviceStatus(device_status_map[dev.name])
                except ValueError:
                    dev.status = DeviceStatus.UNKNOWN

        for lnk in topo.links:
            if lnk.id in link_status_map:
                try:
                    lnk.status = LinkStatus(link_status_map[lnk.id])
                except ValueError:
                    lnk.status = LinkStatus.UNKNOWN

        return topo
