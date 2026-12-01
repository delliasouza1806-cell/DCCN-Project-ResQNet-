"""Device and topology discovery helpers for Packet Tracer."""

from __future__ import annotations

from .models import PTDeviceInfo, PTInterfaceInfo
from .provider import PacketTracerProvider


def parse_ip_interface_brief(output: str) -> list[PTInterfaceInfo]:
    """Parse Cisco IOS `show ip interface brief` output into PTInterfaceInfo list."""
    interfaces: list[PTInterfaceInfo] = []
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 6 and parts[0].lower() != "interface":
            iface_name = parts[0]
            ip_addr = None if parts[1].lower() == "unassigned" else parts[1]
            status = parts[4].lower() == "up"
            proto = parts[5].lower() == "up"
            interfaces.append(
                PTInterfaceInfo(
                    name=iface_name,
                    ip_address=ip_addr,
                    is_up=status,
                    protocol_up=proto,
                )
            )
    return interfaces


async def discover_device_interfaces(
    provider: PacketTracerProvider,
    device_name: str,
) -> PTDeviceInfo:
    """Query a single device's interfaces via IOS CLI."""
    output = await provider.execute_cli(device_name, "show ip interface brief")
    return PTDeviceInfo(
        name=device_name,
        device_type="router",
        interfaces=parse_ip_interface_brief(output),
    )

