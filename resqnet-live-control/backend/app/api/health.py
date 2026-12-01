"""Health check API route."""

from __future__ import annotations

from fastapi import APIRouter

from app.config import settings
from app.services.container import services

router = APIRouter(tags=["health"])


@router.get("/health")
async def get_health() -> dict:
    connected = services.pt_provider.is_connected
    mode = "live" if (connected and not settings.OFFLINE_MODE) else "offline"
    return {
        "status": "ok",
        "mode": mode,
        "version": "1.0.0",
        "uptime": services.uptime,
        "pt_connected": connected,
    }

