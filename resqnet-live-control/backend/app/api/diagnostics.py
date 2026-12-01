"""Diagnostics, OSPF, routing, interfaces, and ACL API routes."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.api.serializers import (
    serialize_diagnostic,
    serialize_interface,
    serialize_ospf_neighbor,
    serialize_ping,
    serialize_routing_entry,
)
from app.models.events import EventCategory, EventSeverity, NetworkEvent
from app.services.container import services

router = APIRouter(tags=["diagnostics"])


class PingRequest(BaseModel):
    source: str
    destination: str
    count: int = 4


class DnsRequest(BaseModel):
    hostname: str = "www.resqnet.local"


class HttpRequest(BaseModel):
    url: str = "http://www.resqnet.local"


@router.post("/diagnostics/ping")
async def run_ping(req: PingRequest) -> dict:
    res = await services.diagnostic_service.ping_test(req.source, req.destination, req.count)
    await services.event_bus.emit(
        NetworkEvent(
            severity=EventSeverity.INFO if res.success else EventSeverity.WARNING,
            category=EventCategory.DIAGNOSTIC,
            title=f"Ping {req.source} -> {req.destination}",
            detail=f"{res.received}/{res.sent} replies, avg RTT {res.avg_rtt} ms",
            source=req.source,
        )
    )
    return serialize_ping(res)


@router.post("/diagnostics/dns")
async def run_dns(req: DnsRequest) -> dict:
    res = await services.diagnostic_service.dns_test(req.hostname)
    await services.event_bus.emit(
        NetworkEvent(
            severity=EventSeverity.INFO,
            category=EventCategory.DIAGNOSTIC,
            title=f"DNS lookup: {req.hostname}",
            detail=res.output,
            source="SRV-PORTAL",
        )
    )
    return serialize_diagnostic(res)


@router.post("/diagnostics/http")
async def run_http(req: HttpRequest) -> dict:
    res = await services.diagnostic_service.http_test(req.url)
    await services.event_bus.emit(
        NetworkEvent(
            severity=EventSeverity.INFO,
            category=EventCategory.DIAGNOSTIC,
            title=f"HTTP check: {req.url}",
            detail=res.output,
            source="PC-CTRL-OPERATOR",
        )
    )
    return serialize_diagnostic(res)


@router.get("/ospf/neighbors")
async def get_ospf_neighbors(device: str = "R-CORE") -> list[dict]:
    neighbors = await services.diagnostic_service.get_ospf_neighbors(device)
    return [serialize_ospf_neighbor(n) for n in neighbors]


@router.get("/diagnostics/ospf/neighbors")
async def get_ospf_neighbors_alt(device: str = "R-CORE") -> list[dict]:
    return await get_ospf_neighbors(device)


@router.get("/diagnostics/ospf/database")
async def get_ospf_database(device: str = "R-CORE") -> dict:
    res = await services.diagnostic_service.get_ospf_database(device)
    return serialize_diagnostic(res)


@router.get("/routing/{device}")
async def get_routing_table(device: str) -> list[dict]:
    entries = await services.diagnostic_service.get_routing_table(device)
    return [serialize_routing_entry(e) for e in entries]


@router.get("/diagnostics/routing/{device}")
async def get_routing_table_alt(device: str) -> list[dict]:
    return await get_routing_table(device)


@router.get("/interfaces/{device}")
async def get_interfaces(device: str) -> list[dict]:
    ifaces = await services.diagnostic_service.get_interfaces(device)
    return [serialize_interface(i) for i in ifaces]


@router.get("/diagnostics/interfaces/{device}")
async def get_interfaces_alt(device: str) -> list[dict]:
    return await get_interfaces(device)


@router.get("/acl/{device}")
async def get_acl(device: str) -> dict:
    rules = await services.diagnostic_service.get_acl(device)
    return {
        "device": device,
        "acl_entries": [
            f"access-list {r.number} {r.action} {r.protocol} {r.source} {r.destination}  ! {r.description}"
            for r in rules
        ],
    }


@router.get("/diagnostics/acl/{device}")
async def get_acl_alt(device: str) -> dict:
    return await get_acl(device)

