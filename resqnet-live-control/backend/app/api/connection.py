"""Packet Tracer IPC connection API routes."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.integrations.packet_tracer.exceptions import PTIntegrationError
from app.models.events import EventCategory, EventSeverity, NetworkEvent
from app.services.container import services

router = APIRouter(prefix="/pt", tags=["packet-tracer"])


class ConnectRequest(BaseModel):
    host: Optional[str] = None
    port: Optional[int] = None
    pkt_file: Optional[str] = None


def _status_payload() -> dict:
    connected = services.pt_provider.is_connected
    mode = "live" if (connected and not settings.OFFLINE_MODE) else "offline"
    return {
        "connected": connected,
        "mode": mode,
        "pkt_file": settings.PKT_FILE_PATH,
        "host": services.pt_provider.host,
        "port": services.pt_provider.port,
        "version": services.pt_provider.pt_version,
    }


@router.get("/status")
async def get_pt_status() -> dict:
    return _status_payload()


@router.post("/connect")
async def connect_pt(req: Optional[ConnectRequest] = None) -> dict:
    host = req.host if (req and req.host) else settings.PT_HOST
    port = req.port if (req and req.port) else settings.PT_PORT
    if req and req.pkt_file:
        settings.PKT_FILE_PATH = req.pkt_file

    try:
        await services.pt_provider.connect(host=host, port=port)
        settings.OFFLINE_MODE = False
        await services.event_bus.emit(
            NetworkEvent(
                severity=EventSeverity.SUCCESS,
                category=EventCategory.CONNECTION,
                title="Connected to Packet Tracer IPC",
                detail=f"Connected to PTMP at {host}:{port}",
                source="PTConnection",
            )
        )
        return _status_payload()
    except PTIntegrationError as exc:
        settings.OFFLINE_MODE = True
        await services.event_bus.emit(
            NetworkEvent(
                severity=EventSeverity.WARNING,
                category=EventCategory.CONNECTION,
                title="Packet Tracer connection unavailable",
                detail=str(exc),
                source="PTConnection",
            )
        )
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/disconnect")
async def disconnect_pt() -> dict:
    await services.pt_provider.disconnect()
    settings.OFFLINE_MODE = True
    await services.event_bus.emit(
        NetworkEvent(
            severity=EventSeverity.INFO,
            category=EventCategory.CONNECTION,
            title="Disconnected from Packet Tracer",
            detail="Switched back to Offline/Demo mode.",
            source="PTConnection",
        )
    )
    return {"message": "Disconnected from Packet Tracer. Offline mode active."}

