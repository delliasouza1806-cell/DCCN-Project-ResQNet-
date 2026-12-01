"""Capability detection and matrix for Packet Tracer IPC integration."""

from __future__ import annotations

from .exceptions import PTIntegrationError
from .models import PTCapabilityReport
from .provider import PacketTracerProvider


async def probe_capabilities(provider: PacketTracerProvider) -> PTCapabilityReport:
    """Probe what PTMP actions are supported by the connected PT instance."""
    report = PTCapabilityReport(
        tcp_connected=provider.is_connected,
        authenticated=provider.is_connected,
        pt_version=provider.pt_version,
    )
    if not provider.is_connected:
        report.notes.append("Packet Tracer IPC is not connected.")
        return report

    try:
        devices = await provider.get_device_list()
        report.topology_supported = len(devices) >= 0
    except PTIntegrationError as exc:
        report.notes.append(f"Topology query failed: {exc}")

    try:
        await provider.execute_cli("R-CORE", "show version")
        report.cli_supported = True
        report.ping_supported = True
    except PTIntegrationError as exc:
        report.notes.append(f"CLI probe failed: {exc}")

    return report

