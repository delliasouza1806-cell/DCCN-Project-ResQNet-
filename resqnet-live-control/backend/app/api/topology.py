"""Network topology API routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.serializers import serialize_device, serialize_link, serialize_topology
from app.services.container import services

router = APIRouter(prefix="/topology", tags=["topology"])


@router.get("")
async def get_topology() -> dict:
    topo = services.topology_service.get_topology()
    return serialize_topology(topo)


@router.get("/devices")
async def get_devices() -> list[dict]:
    topo = services.topology_service.get_topology()
    return [serialize_device(d, topo) for d in topo.devices]


@router.get("/devices/{name}")
async def get_device(name: str) -> dict:
    topo = services.topology_service.get_topology()
    device = services.topology_service.get_device(name)
    if device is None:
        raise HTTPException(status_code=404, detail=f"Device '{name}' not found")
    return serialize_device(device, topo)


@router.get("/links")
async def get_links() -> list[dict]:
    topo = services.topology_service.get_topology()
    return [serialize_link(l) for l in topo.links]

