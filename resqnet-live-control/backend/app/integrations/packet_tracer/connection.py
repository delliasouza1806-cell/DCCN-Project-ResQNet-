"""Low-level PTMP (Packet Tracer Messaging Protocol) TCP client.

PTMP runs over TCP on port 39000 (by default) on localhost when IPC is
enabled in Cisco Packet Tracer (Extensions -> IPC).

Wire protocol (verified against Cisco Packet Tracer 9.0.1 Java framework):
  Framing (text mode, encoding=1):
    <byte_length>\0<payload_bytes>
    where <payload_bytes> consists of null-byte (\0) delimited fields.

  1. Connection Negotiation:
     Client sends type 0 (PTMP_NEGO_REQUEST):
       0\0PTMP\01\0<client_uid>\01\01\01\04\0<timestamp>\00\0\0
     Server replies type 1 (PTMP_NEGO_RESPONSE):
       1\0PTMP\01\0<server_uid>\0<enc>\0<crypt>\0<comp>\0<auth>\0<ts>\0<ka>\0:PTVER...\0

  2. Authentication (MD5, auth=4):
     Client sends type 2 (PTMP_AUTH_REQUEST):  2\0<app_id>\0
     Server sends type 3 (PTMP_AUTH_CHALLENGE): 3\0<challenge>\0
     Client sends type 4 (PTMP_AUTH_RESPONSE): 4\0<app_id>\0<UPPER_MD5(challenge+secret)>\0\0
     Server sends type 5 (PTMP_AUTH_STATUS) on success, or type 7 (PTMP_DISCONNECT) on rejection.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import time
import uuid
from typing import Any, Optional

from .exceptions import (
    PTAuthenticationError,
    PTConnectionError,
    PTTimeoutError,
)


class PTMPConnection:
    """Async TCP client implementing the Packet Tracer 9.x PTMP wire protocol."""

    PTMP_SIGNATURE = "PTMP"
    PTMP_VERSION = 1
    ENCODING_TEXT = 1
    ENCRYPTION_NONE = 1
    COMPRESSION_NONE = 1
    AUTH_MD5 = 4

    MSG_NEGO_REQUEST = 0
    MSG_NEGO_RESPONSE = 1
    MSG_AUTH_REQUEST = 2
    MSG_AUTH_CHALLENGE = 3
    MSG_AUTH_RESPONSE = 4
    MSG_AUTH_STATUS = 5
    MSG_KEEP_ALIVE = 6
    MSG_DISCONNECT = 7
    MSG_IPC = 100

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 39000,
        connect_timeout: float = 5.0,
        read_timeout: float = 10.0,
    ) -> None:
        self.host = host
        self.port = port
        self.connect_timeout = connect_timeout
        self.read_timeout = read_timeout
        self._reader: Optional[asyncio.StreamReader] = None
        self._writer: Optional[asyncio.StreamWriter] = None
        self._connected: bool = False
        self._authenticated: bool = False
        self._server_version: Optional[str] = None
        self._server_uid: Optional[str] = None
        self._lock = asyncio.Lock()
        self._rx_buffer = bytearray()

    @property
    def is_connected(self) -> bool:
        return (
            self._connected
            and self._writer is not None
            and not self._writer.is_closing()
        )

    @property
    def is_authenticated(self) -> bool:
        return self._authenticated

    @property
    def server_version(self) -> Optional[str]:
        return self._server_version

    async def connect(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        app_id: str = "net.netacad.cisco.javafwtest",
        secret: str = "cisco",
    ) -> bool:
        """Open TCP connection to PTMP, negotiate protocol, and authenticate."""
        if host:
            self.host = host
        if port:
            self.port = port

        await self.disconnect()

        try:
            self._reader, self._writer = await asyncio.wait_for(
                asyncio.open_connection(self.host, self.port),
                timeout=self.connect_timeout,
            )
            self._connected = True
        except asyncio.TimeoutError as exc:
            raise PTTimeoutError(
                f"Timed out connecting to Packet Tracer at {self.host}:{self.port}"
            ) from exc
        except OSError as exc:
            raise PTConnectionError(
                f"Cannot connect to Packet Tracer IPC at {self.host}:{self.port}: {exc}. "
                "Ensure Packet Tracer is running and IPC is enabled (Extensions -> IPC)."
            ) from exc

        try:
            await self._negotiate()
            self._authenticated = await self._authenticate(app_id=app_id, secret=secret)
        except Exception:
            await self.disconnect()
            raise

        return True

    async def disconnect(self) -> None:
        """Close the TCP connection cleanly."""
        self._connected = False
        self._authenticated = False
        self._rx_buffer.clear()
        if self._writer is not None:
            try:
                self._writer.close()
                await self._writer.wait_closed()
            except Exception:
                pass
            finally:
                self._writer = None
                self._reader = None

    async def _negotiate(self) -> None:
        """Perform PTMP connection negotiation (PTMP_NEGO_REQUEST / RESPONSE)."""
        client_uid = str(uuid.uuid4())
        ts = str(int(time.time() * 1000))
        fields = [
            str(self.MSG_NEGO_REQUEST),
            self.PTMP_SIGNATURE,
            str(self.PTMP_VERSION),
            client_uid,
            str(self.ENCODING_TEXT),
            str(self.ENCRYPTION_NONE),
            str(self.COMPRESSION_NONE),
            str(self.AUTH_MD5),
            ts,
            "0",  # keepAlivePeriod
            "",   # reserved
        ]
        await self._send_fields(fields)
        resp_bytes = await self._recv_frame()
        parts = resp_bytes.decode("utf-8", errors="replace").split("\x00")
        if not parts or parts[0] != str(self.MSG_NEGO_RESPONSE):
            raise PTConnectionError(f"Unexpected PTMP negotiation response: {parts!r}")
        if len(parts) > 3:
            self._server_uid = parts[3]
        if len(parts) > 10 and parts[10].startswith(":PTVER"):
            self._server_version = parts[10][len(":PTVER"):]

    async def _authenticate(self, app_id: str, secret: str) -> bool:
        """Perform PTMP MD5 challenge-response authentication."""
        await self._send_fields([str(self.MSG_AUTH_REQUEST), app_id])
        chal_bytes = await self._recv_frame()
        chal_parts = chal_bytes.decode("utf-8", errors="replace").split("\x00")

        if not chal_parts:
            raise PTAuthenticationError("Empty PTMP authentication challenge")
        if chal_parts[0] == str(self.MSG_DISCONNECT):
            raise PTAuthenticationError(
                "Packet Tracer disconnected during auth request. "
                "Enable external IPC access in Extensions -> IPC -> Options."
            )
        if chal_parts[0] != str(self.MSG_AUTH_CHALLENGE) or len(chal_parts) < 2:
            raise PTAuthenticationError(f"Unexpected auth challenge frame: {chal_parts!r}")

        challenge = chal_parts[1]
        digest = hashlib.md5(f"{challenge}{secret}".encode("utf-8")).hexdigest().upper()
        await self._send_fields([str(self.MSG_AUTH_RESPONSE), app_id, digest, ""])

        status_bytes = await self._recv_frame()
        status_parts = status_bytes.decode("utf-8", errors="replace").split("\x00")
        msg_type = status_parts[0] if status_parts else ""

        if msg_type == str(self.MSG_DISCONNECT):
            raise PTAuthenticationError(
                "Packet Tracer rejected IPC authentication (PTMP_DISCONNECT). "
                "Open Extensions -> IPC -> Options in Packet Tracer to allow external IPC "
                "connections or configure matching App ID and secret."
            )
        if msg_type != str(self.MSG_AUTH_STATUS):
            raise PTAuthenticationError(f"Unexpected PTMP auth status frame: {status_parts!r}")

        return True

    async def _send_fields(self, fields: list[str]) -> None:
        payload = ("\x00".join(fields) + "\x00").encode("utf-8")
        await self._send_frame(payload)

    async def _send_frame(self, payload: bytes) -> None:
        if not self.is_connected or self._writer is None:
            raise PTConnectionError("Not connected to Packet Tracer")
        header = f"{len(payload)}\x00".encode("utf-8")
        self._writer.write(header + payload)
        await self._writer.drain()

    async def _recv_frame(self) -> bytes:
        if self._reader is None:
            raise PTConnectionError("Not connected to Packet Tracer")

        # Read until we have the null-terminated decimal byte length
        while b"\x00" not in self._rx_buffer:
            try:
                chunk = await asyncio.wait_for(
                    self._reader.read(4096),
                    timeout=self.read_timeout,
                )
            except asyncio.TimeoutError as exc:
                raise PTTimeoutError("Timed out reading PTMP frame length") from exc
            if not chunk:
                self._connected = False
                raise PTConnectionError("Packet Tracer closed the IPC connection")
            self._rx_buffer.extend(chunk)

        sep_idx = self._rx_buffer.index(b"\x00")
        length_str = self._rx_buffer[:sep_idx].decode("ascii", errors="replace")
        del self._rx_buffer[: sep_idx + 1]

        try:
            length = int(length_str)
        except ValueError as exc:
            raise PTConnectionError(f"Invalid PTMP frame length header: {length_str!r}") from exc

        if length < 0 or length > 16 * 1024 * 1024:
            raise PTConnectionError(f"Invalid PTMP frame length: {length}")

        while len(self._rx_buffer) < length:
            try:
                chunk = await asyncio.wait_for(
                    self._reader.read(4096),
                    timeout=self.read_timeout,
                )
            except asyncio.TimeoutError as exc:
                raise PTTimeoutError(f"Timed out reading {length} PTMP bytes") from exc
            if not chunk:
                self._connected = False
                raise PTConnectionError("Packet Tracer closed the IPC connection")
            self._rx_buffer.extend(chunk)

        payload = bytes(self._rx_buffer[:length])
        del self._rx_buffer[:length]
        return payload

    async def send_command(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Send a command frame and return the parsed response dict."""
        async with self._lock:
            if not self.is_connected:
                raise PTConnectionError("PTMP connection is not open")
            raw = json.dumps(payload).encode("utf-8")
            await self._send_frame(raw)
            resp_bytes = await self._recv_frame()
            resp_text = resp_bytes.decode("utf-8", errors="replace")
            try:
                parsed = json.loads(resp_text)
                if isinstance(parsed, dict):
                    return parsed
                return {"raw": parsed}
            except json.JSONDecodeError:
                return {"raw": resp_text}
