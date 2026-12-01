"""Mock TCP server tests for PTMPConnection framing, negotiation, and MD5 auth."""

import asyncio
import hashlib
import json
import pytest

from app.integrations.packet_tracer.connection import PTMPConnection
from app.integrations.packet_tracer.exceptions import (
    PTAuthenticationError,
    PTConnectionError,
)
from app.integrations.packet_tracer.provider import PacketTracerProvider


async def _read_ptmp_frame(reader: asyncio.StreamReader) -> bytes:
    buf = bytearray()
    while b"\x00" not in buf:
        chunk = await reader.read(4096)
        assert chunk, "EOF before length delimiter"
        buf.extend(chunk)
    idx = buf.index(b"\x00")
    length = int(buf[:idx].decode("ascii"))
    rest = bytes(buf[idx + 1 :])
    while len(rest) < length:
        rest += await reader.readexactly(length - len(rest))
    return rest[:length]


def _write_ptmp_frame(writer: asyncio.StreamWriter, payload: bytes) -> None:
    writer.write(f"{len(payload)}\x00".encode("utf-8") + payload)


@pytest.mark.asyncio
async def test_ptmp_mock_server_roundtrip():
    async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        # 1. Read PTMP_NEGO_REQUEST
        nego_req = (await _read_ptmp_frame(reader)).decode("utf-8").split("\x00")
        assert nego_req[0] == "0"
        assert nego_req[1] == "PTMP"
        nego_resp = (
            "1\x00PTMP\x001\x00{server-uid}\x001\x001\x001\x004\x00"
            "20261201000000\x000\x00:PTVER9.0.1.0858\x00"
        ).encode("utf-8")
        _write_ptmp_frame(writer, nego_resp)
        await writer.drain()

        # 2. Read PTMP_AUTH_REQUEST
        auth_req = (await _read_ptmp_frame(reader)).decode("utf-8").split("\x00")
        assert auth_req[0] == "2"
        app_id = auth_req[1]

        challenge = "TestChallenge123"
        _write_ptmp_frame(writer, f"3\x00{challenge}\x00".encode("utf-8"))
        await writer.drain()

        # 3. Read PTMP_AUTH_RESPONSE
        auth_resp = (await _read_ptmp_frame(reader)).decode("utf-8").split("\x00")
        assert auth_resp[0] == "4"
        expected_digest = (
            hashlib.md5(f"{challenge}cisco".encode("utf-8")).hexdigest().upper()
        )
        assert auth_resp[1] == app_id
        assert auth_resp[2] == expected_digest
        _write_ptmp_frame(writer, b"5\x001\x00")
        await writer.drain()

        # 4. Read command frame
        cmd_raw = await _read_ptmp_frame(reader)
        cmd = json.loads(cmd_raw.decode("utf-8"))
        resp = json.dumps({"output": f"MOCK_OK:{cmd['command']}"}).encode("utf-8")
        _write_ptmp_frame(writer, resp)
        await writer.drain()
        writer.close()

    server = await asyncio.start_server(handle_client, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    try:
        provider = PacketTracerProvider(host="127.0.0.1", port=port)
        assert await provider.connect() is True
        assert provider.pt_version == "9.0.1.0858"
        output = await provider.execute_cli("R-CORE", "show ip ospf neighbor")
        assert output == "MOCK_OK:show ip ospf neighbor"
        await provider.disconnect()
    finally:
        server.close()
        await server.wait_closed()


@pytest.mark.asyncio
async def test_ptmp_auth_rejected_disconnect():
    async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        await _read_ptmp_frame(reader)
        _write_ptmp_frame(
            writer,
            b"1\x00PTMP\x001\x00{srv}\x001\x001\x001\x004\x000\x000\x00:PTVER9.0.1\x00",
        )
        await writer.drain()

        await _read_ptmp_frame(reader)  # auth request
        _write_ptmp_frame(writer, b"3\x00CHAL\x00")
        await writer.drain()

        await _read_ptmp_frame(reader)  # auth response
        _write_ptmp_frame(writer, b"7\x00\x00")  # PTMP_DISCONNECT
        await writer.drain()
        writer.close()

    server = await asyncio.start_server(handle_client, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    try:
        conn = PTMPConnection(host="127.0.0.1", port=port)
        with pytest.raises(PTAuthenticationError):
            await conn.connect()
    finally:
        server.close()
        await server.wait_closed()


@pytest.mark.asyncio
async def test_ptmp_connection_refused():
    conn = PTMPConnection(host="127.0.0.1", port=39999, connect_timeout=1.0)
    with pytest.raises(PTConnectionError):
        await conn.connect()
