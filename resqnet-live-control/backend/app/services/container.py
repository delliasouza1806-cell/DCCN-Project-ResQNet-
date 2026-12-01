"""Application-wide singleton service container."""

from __future__ import annotations

import time

from app.config import settings
from app.integrations.packet_tracer.provider import PacketTracerProvider
from app.safety.backup import BackupService
from app.safety.validator import SafetyValidator
from app.scenarios.engine import ScenarioEngine
from app.services.diagnostic_service import DiagnosticService
from app.services.event_bus import EventBus
from app.services.topology_service import TopologyService


class ServiceContainer:
    """Holds shared service instances for FastAPI route handlers."""

    def __init__(self) -> None:
        self.start_time: float = time.time()
        self.pt_provider = PacketTracerProvider(
            host=settings.PT_HOST,
            port=settings.PT_PORT,
        )
        self.event_bus = EventBus()
        self.topology_service = TopologyService()
        self.diagnostic_service = DiagnosticService(pt_provider=self.pt_provider)
        self.safety_validator = SafetyValidator()
        self.backup_service = BackupService()
        self.scenario_engine = ScenarioEngine(
            pt_provider=self.pt_provider,
            backup_service=self.backup_service,
        )

    @property
    def uptime(self) -> float:
        return round(time.time() - self.start_time, 1)


services = ServiceContainer()

