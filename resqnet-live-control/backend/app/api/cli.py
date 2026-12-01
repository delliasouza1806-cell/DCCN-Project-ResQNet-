"""Safe CLI execution API route."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.integrations.packet_tracer.exceptions import PTIntegrationError
from app.models.events import EventCategory, EventSeverity, NetworkEvent
from app.safety.validator import CommandClassification
from app.services.container import services

router = APIRouter(prefix="/cli", tags=["cli"])


class CLIRequest(BaseModel):
    device: str
    command: str
    confirmed: bool = False


def _offline_cli_output(device: str, command: str) -> str:
    cmd = command.strip().lower()
    if cmd.startswith("show ip ospf neighbor"):
        return (
            f"[OFFLINE MODE] {device}# {command}\n"
            "Neighbor ID     Pri   State           Dead Time   Address         Interface\n"
            "2.2.2.2           1   FULL/DR         00:00:34    172.16.0.2      GigabitEthernet0/1\n"
            "3.3.3.3           1   FULL/DR         00:00:36    172.16.0.6      GigabitEthernet0/2\n"
            "4.4.4.4           1   FULL/DR         00:00:33    172.16.0.10     GigabitEthernet0/3\n"
            "5.5.5.5           1   FULL/DR         00:00:35    172.16.0.14     GigabitEthernet0/4\n"
            "6.6.6.6           1   FULL/DR         00:00:37    172.16.0.18     GigabitEthernet0/5"
        )
    if cmd.startswith("show ip route"):
        return (
            f"[OFFLINE MODE] {device}# {command}\n"
            "Codes: C - connected, S - static, O - OSPF, IA - OSPF inter area\n"
            "O    10.1.0.0/26 [110/2] via 172.16.0.6, 00:12:41, GigabitEthernet0/2\n"
            "O    10.2.0.0/26 [110/2] via 172.16.0.10, 00:12:41, GigabitEthernet0/3\n"
            "O    10.3.0.0/26 [110/2] via 172.16.0.14, 00:12:41, GigabitEthernet0/4\n"
            "O    10.10.0.0/26 [110/2] via 172.16.0.2, 00:12:41, GigabitEthernet0/1\n"
            "O    10.20.0.0/26 [110/2] via 172.16.0.18, 00:12:41, GigabitEthernet0/5"
        )
    if cmd.startswith("show ip interface brief"):
        return (
            f"[OFFLINE MODE] {device}# {command}\n"
            "Interface              IP-Address      OK? Method Status                Protocol\n"
            "GigabitEthernet0/0     10.1.0.1        YES manual up                    up\n"
            "GigabitEthernet0/1     172.16.0.6      YES manual up                    up\n"
            "GigabitEthernet0/2     172.16.0.21     YES manual up                    up"
        )
    if cmd.startswith("show access-lists"):
        return (
            f"[OFFLINE MODE] {device}# {command}\n"
            "Extended IP access list 110\n"
            "    10 deny ip 10.20.0.0 0.0.0.127 10.1.0.0 0.0.0.63\n"
            "    20 deny ip 10.20.0.0 0.0.0.127 10.1.0.128 0.0.0.63\n"
            "    30 permit ip any any"
        )
    return f"[OFFLINE MODE] {device}# {command}\nCommand accepted in offline simulation mode."


@router.post("/execute")
async def execute_cli(req: CLIRequest) -> dict:
    allowed, reason = services.safety_validator.validate_command(req.command)
    if not allowed:
        raise HTTPException(status_code=403, detail=reason)

    classification = services.safety_validator.classify_command(req.command)
    if classification == CommandClassification.DISRUPTIVE and not req.confirmed:
        raise HTTPException(
            status_code=409,
            detail="Disruptive command requires confirmation.",
        )

    offline = settings.OFFLINE_MODE or not services.pt_provider.is_connected
    if offline:
        output = _offline_cli_output(req.device, req.command)
        success = True
    else:
        try:
            output = await services.pt_provider.execute_cli(req.device, req.command)
            success = True
        except PTIntegrationError as exc:
            output = str(exc)
            success = False

    await services.event_bus.emit(
        NetworkEvent(
            severity=EventSeverity.INFO if success else EventSeverity.ERROR,
            category=EventCategory.DEVICE,
            title=f"CLI on {req.device}: {req.command}",
            detail=f"Classification={classification.value}, mode={'offline' if offline else 'live'}",
            source=req.device,
        )
    )

    return {
        "device": req.device,
        "command": req.command,
        "output": output,
        "success": success,
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }

