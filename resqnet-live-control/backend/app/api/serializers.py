"""JSON serializers adapting backend Pydantic models to frontend TypeScript schemas."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.models.events import NetworkEvent
from app.models.experiment import (
    DiagnosticResult,
    ExperimentResult,
    ExperimentStatus,
    ExperimentType,
    PingResult,
)
from app.models.network import (
    DeviceType,
    NetworkDevice,
    NetworkInterface,
    NetworkLink,
    NetworkTopology,
    OSPFNeighbor,
    RoutingEntry,
)
from app.scenarios.engine import EXPERIMENT_DEFINITIONS


_EXPERIMENT_ALIASES: dict[str, ExperimentType] = {
    "E1_BASELINE": ExperimentType.E1_BASELINE,
    "E2_H1_LINK_FAIL": ExperimentType.E2_H1_LINK_FAILURE,
    "E2_H1_LINK_FAILURE": ExperimentType.E2_H1_LINK_FAILURE,
    "E3_H3_LINK_FAIL": ExperimentType.E3_H3_LINK_FAILURE,
    "E3_H3_LINK_FAILURE": ExperimentType.E3_H3_LINK_FAILURE,
    "E4_DUAL_FAILURE": ExperimentType.E4_DUAL_FAILURE,
    "E5_OSPF_CONVERGENCE": ExperimentType.E5_OSPF_CONVERGENCE,
    "E6_ACL_VERIFY": ExperimentType.E6_ACL_SECURITY,
    "E6_ACL_SECURITY": ExperimentType.E6_ACL_SECURITY,
    "E7_STATIC_ROUTING": ExperimentType.E7_STATIC_ROUTING,
}

_FRONTEND_EXP_KEY: dict[ExperimentType, str] = {
    ExperimentType.E1_BASELINE: "E1_BASELINE",
    ExperimentType.E2_H1_LINK_FAILURE: "E2_H1_LINK_FAIL",
    ExperimentType.E3_H3_LINK_FAILURE: "E3_H3_LINK_FAIL",
    ExperimentType.E4_DUAL_FAILURE: "E4_DUAL_FAILURE",
    ExperimentType.E5_OSPF_CONVERGENCE: "E5_OSPF_CONVERGENCE",
    ExperimentType.E6_ACL_SECURITY: "E6_ACL_VERIFY",
    ExperimentType.E7_STATIC_ROUTING: "E7_STATIC_ROUTING",
}


def resolve_experiment_type(raw: str) -> ExperimentType:
    key = raw.strip().upper()
    if key in _EXPERIMENT_ALIASES:
        return _EXPERIMENT_ALIASES[key]
    return ExperimentType(key)


def serialize_interface(iface: NetworkInterface) -> dict[str, Any]:
    return {
        "name": iface.name,
        "ip_address": iface.ip_address or "",
        "subnet_mask": iface.subnet_mask or "",
        "status": iface.status.value.lower(),
        "description": iface.description or "",
        "speed": iface.speed or "1Gbps",
        "duplex": "full",
    }


def serialize_device(dev: NetworkDevice, topo: NetworkTopology) -> dict[str, Any]:
    dev_type = dev.device_type.value.lower()
    if dev.name == "R-CORE" and dev.device_type == DeviceType.ROUTER:
        dev_type = "multilayer_switch"
    dev_vlans = [
        {
            "id": v.id,
            "name": v.name,
            "subnet": v.subnet,
            "gateway": v.gateway,
            "ports": [],
        }
        for v in topo.vlans
        if v.associated_device.lower() == dev.name.lower()
    ]
    mgmt_ip = dev.ip_addresses[0] if dev.ip_addresses else ""
    router_id_map = {
        "R-CORE": "1.1.1.1",
        "R-CTRL": "2.2.2.2",
        "R-H1": "3.3.3.3",
        "R-H2": "4.4.4.4",
        "R-H3": "5.5.5.5",
        "R-AMB": "6.6.6.6",
    }
    return {
        "name": dev.name,
        "device_type": dev_type,
        "model": dev.model,
        "status": dev.status.value.lower(),
        "interfaces": [serialize_interface(i) for i in dev.interfaces],
        "vlans": dev_vlans,
        "router_id": router_id_map.get(dev.name, ""),
        "hostname": dev.name,
        "management_ip": mgmt_ip,
    }


def serialize_link(link: NetworkLink) -> dict[str, Any]:
    return {
        "id": link.id,
        "source_device": link.source_device,
        "source_interface": link.source_interface,
        "target_device": link.dest_device,
        "target_interface": link.dest_interface,
        "subnet": "",
        "status": link.status.value.lower(),
        "link_type": link.link_type.value.lower(),
        "ospf_cost": link.ospf_cost or 1,
        "bandwidth": "1Gbps",
    }


def serialize_ospf_neighbor(n: OSPFNeighbor) -> dict[str, Any]:
    return {
        "router_id": n.router_id,
        "neighbor_id": n.neighbor_id,
        "state": n.state,
        "interface": n.interface,
        "dead_time": n.dead_time,
        "address": "",
        "priority": n.priority,
    }


def serialize_routing_entry(r: RoutingEntry) -> dict[str, Any]:
    return {
        "network": r.network,
        "mask": r.mask,
        "next_hop": r.next_hop or "directly connected",
        "interface": r.interface or "",
        "protocol": r.protocol,
        "metric": r.metric,
        "administrative_distance": r.admin_distance,
    }


def serialize_topology(topo: NetworkTopology) -> dict[str, Any]:
    return {
        "devices": [serialize_device(d, topo) for d in topo.devices],
        "links": [serialize_link(l) for l in topo.links],
        "ospf_neighbors": [serialize_ospf_neighbor(n) for n in topo.ospf_neighbors],
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


def serialize_ping(res: PingResult) -> dict[str, Any]:
    loss_pct = round((res.lost / res.sent) * 100, 1) if res.sent else 0.0
    return {
        "source": res.source,
        "destination": res.destination,
        "packets_sent": res.sent,
        "packets_received": res.received,
        "packets_lost": res.lost,
        "loss_percent": loss_pct,
        "rtt_min": res.min_rtt,
        "rtt_avg": res.avg_rtt,
        "rtt_max": res.max_rtt,
        "success": res.success,
        "output": (
            f"Sending {res.sent} ICMP Echoes to {res.destination} from {res.source}\n"
            f"Success rate is {100.0 - loss_pct:.0f}% ({res.received}/{res.sent}), "
            f"round-trip min/avg/max = {res.min_rtt}/{res.avg_rtt}/{res.max_rtt} ms"
        ),
    }


def serialize_diagnostic(res: DiagnosticResult) -> dict[str, Any]:
    return {
        "test_type": res.test_type,
        "target": res.target,
        "success": res.success,
        "response_time_ms": 4.5,
        "output": res.output,
        "details": {"timestamp": res.timestamp.isoformat() + "Z"},
    }


def _map_exp_status(status: ExperimentStatus) -> str:
    if status == ExperimentStatus.IDLE:
        return "idle"
    if status in (
        ExperimentStatus.PREPARING,
        ExperimentStatus.BASELINE,
        ExperimentStatus.DISRUPTING,
        ExperimentStatus.MEASURING,
        ExperimentStatus.RECOVERING,
        ExperimentStatus.VERIFYING,
    ):
        return "running"
    if status == ExperimentStatus.COMPLETED:
        return "completed"
    if status == ExperimentStatus.FAILED:
        return "failed"
    return "aborted"


def serialize_experiment(res: ExperimentResult) -> dict[str, Any]:
    defn = EXPERIMENT_DEFINITIONS[res.experiment_type]
    fe_key = _FRONTEND_EXP_KEY[res.experiment_type]
    return {
        "experiment_type": fe_key,
        "title": defn["title"],
        "description": defn["description"],
        "status": _map_exp_status(res.status),
        "steps": [
            {
                "step_number": s.index,
                "description": s.description,
                "status": _map_exp_status(s.status),
                "output": s.output or "",
                "started_at": s.started_at.isoformat() + "Z" if s.started_at else "",
                "completed_at": s.completed_at.isoformat() + "Z" if s.completed_at else "",
            }
            for s in res.steps
        ],
        "started_at": res.started_at.isoformat() + "Z" if res.started_at else "",
        "completed_at": res.completed_at.isoformat() + "Z" if res.completed_at else "",
        "success": res.status == ExperimentStatus.COMPLETED,
        "metrics": res.metrics,
        "summary": res.notes,
    }


def serialize_event(ev: NetworkEvent) -> dict[str, Any]:
    sev = ev.severity.value.lower()
    if sev == "success":
        sev = "info"
    return {
        "id": ev.id,
        "timestamp": ev.timestamp.isoformat() + "Z",
        "severity": sev,
        "category": ev.category.value.lower(),
        "title": ev.title,
        "detail": ev.detail,
        "source": ev.source,
    }

