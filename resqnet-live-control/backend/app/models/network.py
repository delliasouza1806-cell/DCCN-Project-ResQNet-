"""Pydantic models describing the full ResQNet network topology."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ── Enums ────────────────────────────────────────────────────────────────────

class DeviceType(str, Enum):
    ROUTER = "ROUTER"
    SWITCH = "SWITCH"
    SERVER = "SERVER"
    PC = "PC"


class DeviceStatus(str, Enum):
    UP = "UP"
    DOWN = "DOWN"
    UNKNOWN = "UNKNOWN"


class LinkStatus(str, Enum):
    UP = "UP"
    DOWN = "DOWN"
    UNKNOWN = "UNKNOWN"


class LinkType(str, Enum):
    PRIMARY = "PRIMARY"
    BACKUP = "BACKUP"


# ── Core models ──────────────────────────────────────────────────────────────

class NetworkInterface(BaseModel):
    name: str
    ip_address: Optional[str] = None
    subnet_mask: Optional[str] = None
    status: DeviceStatus = DeviceStatus.UNKNOWN
    speed: Optional[str] = None
    description: Optional[str] = None
    ospf_cost: Optional[int] = None


class NetworkDevice(BaseModel):
    name: str
    device_type: DeviceType
    model: str
    ip_addresses: list[str] = Field(default_factory=list)
    interfaces: list[NetworkInterface] = Field(default_factory=list)
    status: DeviceStatus = DeviceStatus.UNKNOWN


class NetworkLink(BaseModel):
    id: str
    source_device: str
    source_interface: str
    dest_device: str
    dest_interface: str
    link_type: LinkType = LinkType.PRIMARY
    ospf_cost: Optional[int] = None
    status: LinkStatus = LinkStatus.UNKNOWN


class OSPFNeighbor(BaseModel):
    router_id: str
    neighbor_id: str
    state: str = "FULL"
    interface: str = ""
    priority: int = 1
    dead_time: str = "00:00:40"


class RoutingEntry(BaseModel):
    network: str
    mask: str
    next_hop: Optional[str] = None
    interface: Optional[str] = None
    protocol: str = "OSPF"
    metric: int = 0
    admin_distance: int = 110


class VLANInfo(BaseModel):
    id: int
    name: str
    subnet: str
    gateway: str
    associated_device: str


class ACLRule(BaseModel):
    number: int
    action: str  # permit / deny
    protocol: str
    source: str
    destination: str
    description: str = ""


class NetworkTopology(BaseModel):
    devices: list[NetworkDevice] = Field(default_factory=list)
    links: list[NetworkLink] = Field(default_factory=list)
    ospf_neighbors: list[OSPFNeighbor] = Field(default_factory=list)
    vlans: list[VLANInfo] = Field(default_factory=list)
