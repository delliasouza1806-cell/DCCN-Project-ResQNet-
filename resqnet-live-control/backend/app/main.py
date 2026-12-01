"""FastAPI application entry point for ResQNet Live Network Control Centre."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import (
    cli_router,
    connection_router,
    diagnostics_router,
    events_router,
    experiments_router,
    health_router,
    reports_router,
    topology_router,
)
from app.config import settings
from app.models.events import EventCategory, EventSeverity, NetworkEvent
from app.services.container import services


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Application startup/shutdown lifecycle."""
    for directory in (
        settings.BACKUP_DIR,
        settings.LOG_DIR,
        settings.EVIDENCE_DIR,
        settings.EXPERIMENT_DIR,
    ):
        Path(directory).mkdir(parents=True, exist_ok=True)

    await services.event_bus.emit(
        NetworkEvent(
            severity=EventSeverity.INFO,
            category=EventCategory.SYSTEM,
            title="ResQNet Control Centre started",
            detail="Backend initialized in Offline/Demo mode. Connect PT IPC to enable Live mode.",
            source="System",
        )
    )
    yield
    if services.pt_provider.is_connected:
        await services.pt_provider.disconnect()


app = FastAPI(
    title="ResQNet Live Network Control Centre",
    description="Local-only network monitoring, diagnostics, and controlled failover testing for ResQNet.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8642",
        "http://127.0.0.1:8642",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {exc}"},
    )


for router in (
    health_router,
    connection_router,
    topology_router,
    diagnostics_router,
    experiments_router,
    events_router,
    cli_router,
    reports_router,
):
    app.include_router(router, prefix="/api")


frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")

