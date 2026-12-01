"""Dataclasses representing raw Packet Tracer IPC discovery objects."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PTInterfaceInfo:
    """Raw interface record retrieved from Packet Tracer."""

    name: str
    ip_address: Optional[str] = None
    subnet_mask: Optional[str] = None
    is_up: bool = False
    protocol_up: bool = False
    mac_address: Optional[str] = None


@dataclass
class PTDeviceInfo:
    """Raw device record retrieved from Packet Tracer."""

    name: str
    device_type: str
    model: str = ""
    power_on: bool = True
    interfaces: list[PTInterfaceInfo] = field(default_factory=list)


@dataclass
class PTLinkInfo:
    """Raw link record retrieved from Packet Tracer."""

    source_device: str
    source_port: str
    target_device: str
    target_port: str
    is_up: bool = False


@dataclass
class PTCapabilityReport:
    """Result of probing PTMP capabilities on a live PT instance."""

    tcp_connected: bool = False
    authenticated: bool = False
    pt_version: str = "unknown"
    cli_supported: bool = False
    topology_supported: bool = False
    ping_supported: bool = False
    simulation_supported: bool = False
    notes: list[str] = field(default_factory=list)

