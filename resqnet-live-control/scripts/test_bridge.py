#!/usr/bin/env python3
"""Proof-of-concept bridge test script for Packet Tracer PTMP on port 39000."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.integrations.packet_tracer.exceptions import PTIntegrationError
from app.integrations.packet_tracer.provider import PacketTracerProvider


async def main() -> int:
    host = "127.0.0.1"
    port = 39000
    print(f"[ResQNet Bridge Probe] Connecting to Packet Tracer IPC at {host}:{port}...")
    provider = PacketTracerProvider(host=host, port=port)
    try:
        await provider.connect()
        print("  [OK] Connected to Packet Tracer IPC!")
        devices = await provider.get_device_list()
        print(f"  [OK] Discovered {len(devices)} device(s).")
        await provider.disconnect()
        return 0
    except PTIntegrationError as exc:
        print(f"  [UNAVAILABLE] {exc}")
        print(
            "\nNote: Ensure Cisco Packet Tracer is open with a .pkt file loaded, and\n"
            "Extensions -> IPC -> Configure Apps -> Always listen on start is enabled."
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

