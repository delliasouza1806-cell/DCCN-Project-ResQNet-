"""High-level Packet Tracer provider wrapping PTMPConnection."""

from __future__ import annotations

from typing import Any, Optional

from .connection import PTMPConnection
from .exceptions import PTCommandError, PTConnectionError


class PacketTracerProvider:
    """Async provider interface used by backend services to talk to Packet Tracer."""

    def __init__(self, host: str = "127.0.0.1", port: int = 39000) -> None:
        self._conn = PTMPConnection(host=host, port=port)
        self._host = host
        self._port = port
        self._pt_version = "9.0.1"

    @property
    def is_connected(self) -> bool:
        return self._conn.is_connected

    @property
    def host(self) -> str:
        return self._host

    @property
    def port(self) -> int:
        return self._port

    @property
    def pt_version(self) -> str:
        return self._conn.server_version or self._pt_version

    async def connect(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
    ) -> bool:
        """Connect to the running Packet Tracer IPC server."""
        if host:
            self._host = host
        if port:
            self._port = port
        return await self._conn.connect(host=self._host, port=self._port)

    async def disconnect(self) -> None:
        """Disconnect from Packet Tracer."""
        await self._conn.disconnect()

    async def execute_cli(self, device: str, command: str) -> str:
        """Execute an IOS CLI command on a target device via PTMP."""
        if not self.is_connected:
            raise PTConnectionError("Packet Tracer is not connected")
        resp = await self._conn.send_command(
            {
                "action": "execute_cli",
                "device": device,
                "command": command,
            }
        )
        if resp.get("error"):
            raise PTCommandError(str(resp["error"]))
        return str(resp.get("output", resp.get("raw", "")))

    async def get_device_list(self) -> list[dict[str, Any]]:
        """Query the list of devices in the open Packet Tracer topology."""
        if not self.is_connected:
            raise PTConnectionError("Packet Tracer is not connected")
        resp = await self._conn.send_command({"action": "get_devices"})
        devices = resp.get("devices")
        if isinstance(devices, list):
            return devices
        return []

    async def get_topology(self) -> dict[str, Any]:
        """Query full topology (devices + links) from Packet Tracer."""
        if not self.is_connected:
            raise PTConnectionError("Packet Tracer is not connected")
        return await self._conn.send_command({"action": "get_topology"})

    async def ping(self, source: str, dest: str, count: int = 4) -> dict[str, Any]:
        """Run a ping from `source` device to `dest` IP via PTMP."""
        output = await self.execute_cli(source, f"ping {dest} repeat {count}")
        return {"source": source, "destination": dest, "output": output}

