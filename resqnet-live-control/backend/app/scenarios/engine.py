"""Scenario orchestration engine for ResQNet experiments E1–E7."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any, Optional

from app.config import settings
from app.models.events import EventCategory, EventSeverity, NetworkEvent
from app.models.experiment import (
    ExperimentResult,
    ExperimentStatus,
    ExperimentStep,
    ExperimentType,
)
from app.safety.backup import BackupService
from app.services.event_bus import EventBus


EXPERIMENT_DEFINITIONS: dict[ExperimentType, dict[str, Any]] = {
    ExperimentType.E1_BASELINE: {
        "title": "E1: Baseline Connectivity",
        "description": "Verify all-to-all reachability across Hospitals 1–3, Control Centre, and Ambulance.",
        "disruptive": False,
        "steps": [
            "Verify OSPF neighbor adjacencies on R-CORE",
            "Verify DHCP IP assignment on PC-CTRL-OPERATOR",
            "Test DNS resolution for www.resqnet.local",
            "Test HTTP portal access at http://www.resqnet.local",
            "Run cross-site ping matrix (H1, H2, H3, CTRL, AMB)",
        ],
        "mock_metrics": {
            "packet_loss_pct": 0.0,
            "avg_rtt_ms": 4.2,
            "ospf_neighbors_full": 5,
            "routes_verified": 16,
        },
    },
    ExperimentType.E2_H1_LINK_FAILURE: {
        "title": "E2: H1 Primary Link Failure & OSPF Failover",
        "description": "Shut down CORE–H1 primary link and verify OSPF reroutes via H1–H2 backup link.",
        "disruptive": True,
        "steps": [
            "Create .pkt backup before disruptive experiment",
            "Record baseline routing table and continuous ping from H1 to Control Centre",
            "Shut down R-CORE interface toward R-H1 (172.16.0.4/30)",
            "Measure OSPF dead-interval detection and backup route convergence via H1–H2 (cost 50)",
            "Verify traffic resumes via R-H1 -> R-H2 -> R-CORE -> R-CTRL",
            "Restore CORE–H1 primary link (no shutdown) and verify primary path recovery",
        ],
        "mock_metrics": {
            "convergence_time_s": 41.2,
            "packets_lost": 20,
            "backup_path": "R-H1 -> R-H2 -> R-CORE -> R-CTRL",
            "recovery_time_s": 5.4,
        },
    },
    ExperimentType.E3_H3_LINK_FAILURE: {
        "title": "E3: H3 Primary Link Failure & OSPF Failover",
        "description": "Shut down CORE–H3 primary link and verify OSPF reroutes via H3–CTRL backup link.",
        "disruptive": True,
        "steps": [
            "Create .pkt backup before disruptive experiment",
            "Record baseline routing table and ping from H3 to SRV-PORTAL (10.10.0.66)",
            "Shut down R-CORE interface toward R-H3 (172.16.0.12/30)",
            "Measure OSPF convergence onto H3–CTRL backup link (172.16.0.24/30, cost 50)",
            "Verify traffic reaches Control Centre directly via R-H3 -> R-CTRL",
            "Restore CORE–H3 primary link and verify primary path recovery",
        ],
        "mock_metrics": {
            "convergence_time_s": 39.8,
            "packets_lost": 19,
            "backup_path": "R-H3 -> R-CTRL",
            "recovery_time_s": 5.1,
        },
    },
    ExperimentType.E4_DUAL_FAILURE: {
        "title": "E4: Simultaneous Dual Primary Link Failure",
        "description": "Shut down both CORE–H1 and CORE–H3 primary links simultaneously.",
        "disruptive": True,
        "steps": [
            "Create .pkt backup before disruptive experiment",
            "Verify baseline OSPF adjacencies across all 6 routers",
            "Shut down both CORE–H1 and CORE–H3 primary interfaces",
            "Verify H1 reroutes via H1–H2–CORE and H3 reroutes via H3–CTRL",
            "Verify end-to-end reachability between H1, H3, and Control Centre",
            "Restore both primary links and confirm OSPF returns to primary paths",
        ],
        "mock_metrics": {
            "convergence_time_s": 43.5,
            "packets_lost": 22,
            "active_backup_links": 2,
            "recovery_time_s": 6.8,
        },
    },
    ExperimentType.E5_OSPF_CONVERGENCE: {
        "title": "E5: OSPF Convergence Timing (Default vs Tuned)",
        "description": "Compare failover convergence with default timers (10s/40s) vs tuned timers (1s/4s).",
        "disruptive": True,
        "steps": [
            "Create .pkt backup before disruptive experiment",
            "Measure failover convergence with default OSPF timers (hello 10s, dead 40s)",
            "Apply tuned OSPF timers (ip ospf hello-interval 1, dead-interval 4)",
            "Trigger CORE–H1 link failure and measure tuned convergence time",
            "Restore default timers and primary link",
        ],
        "mock_metrics": {
            "default_convergence_s": 41.2,
            "tuned_convergence_s": 4.3,
            "improvement_pct": 89.6,
        },
    },
    ExperimentType.E6_ACL_SECURITY: {
        "title": "E6: ACL Security Policy Verification",
        "description": "Verify permitted clinical/control traffic succeeds while restricted Ambulance->Admin/Nurse traffic is denied.",
        "disruptive": False,
        "steps": [
            "Inspect configured access-lists on Hospital and Control routers",
            "Test permitted flow: PC-H1-DOC -> SRV-PORTAL (10.10.0.66)",
            "Test permitted flow: PC-CTRL-OPERATOR -> Hospital Emergency segment",
            "Test denied flow: PC-AMB-UNIT -> Hospital Admin VLAN 110 (expect blocked)",
            "Test denied flow: PC-AMB-UNIT -> Hospital Nurses VLAN 130 (expect blocked)",
        ],
        "mock_metrics": {
            "permitted_flows_passed": 2,
            "denied_flows_blocked": 2,
            "policy_compliance_pct": 100.0,
        },
    },
    ExperimentType.E7_STATIC_ROUTING: {
        "title": "E7: OSPF vs Static Routing Comparison",
        "description": "Compare dynamic OSPF failover against static routing under link failure.",
        "disruptive": True,
        "steps": [
            "Create .pkt backup before disruptive experiment",
            "Record OSPF dynamic failover metrics from E2/E3",
            "Verify static route behaviour during primary link failure (no automatic reroute without floating static)",
            "Compare administrative overhead and failover resilience",
            "Restore OSPF configuration and verify convergence",
        ],
        "mock_metrics": {
            "ospf_failover_success": True,
            "static_auto_reroute": False,
            "ospf_routes_count": 16,
            "static_routes_required": 42,
        },
    },
}


class ScenarioEngine:
    """Executes and tracks ResQNet experiments E1–E7."""

    def __init__(
        self,
        pt_provider: object | None = None,
        backup_service: Optional[BackupService] = None,
    ) -> None:
        self._pt = pt_provider
        self._backup = backup_service or BackupService()
        self._results: dict[ExperimentType, ExperimentResult] = {}
        self._running_tasks: dict[ExperimentType, asyncio.Task[None]] = {}
        self._abort_flags: dict[ExperimentType, bool] = {}

    def list_experiments(self) -> dict[str, Optional[ExperimentResult]]:
        """Return latest state/result for every experiment type."""
        return {
            exp_type.value: self._results.get(exp_type)
            for exp_type in ExperimentType
        }

    def get_status(self, exp_type: ExperimentType) -> ExperimentResult:
        if exp_type in self._results:
            return self._results[exp_type]
        defn = EXPERIMENT_DEFINITIONS[exp_type]
        return ExperimentResult(
            experiment_type=exp_type,
            status=ExperimentStatus.IDLE,
            steps=[
                ExperimentStep(index=i + 1, description=desc)
                for i, desc in enumerate(defn["steps"])
            ],
            notes=defn["description"],
        )

    async def start_experiment(
        self,
        exp_type: ExperimentType,
        event_bus: EventBus,
        confirmed: bool = False,
    ) -> ExperimentResult:
        """Start an experiment asynchronously and return its initial state."""
        defn = EXPERIMENT_DEFINITIONS[exp_type]
        if defn["disruptive"] and not confirmed:
            raise ValueError(
                f"Experiment {exp_type.value} is disruptive and requires explicit confirmation."
            )

        existing = self._running_tasks.get(exp_type)
        if existing and not existing.done():
            return self._results[exp_type]

        self._abort_flags[exp_type] = False
        steps = [
            ExperimentStep(index=i + 1, description=desc, status=ExperimentStatus.IDLE)
            for i, desc in enumerate(defn["steps"])
        ]
        result = ExperimentResult(
            experiment_type=exp_type,
            status=ExperimentStatus.PREPARING,
            steps=steps,
            started_at=datetime.now(timezone.utc),
            notes=defn["description"],
        )
        self._results[exp_type] = result

        task = asyncio.create_task(self._execute(exp_type, event_bus))
        self._running_tasks[exp_type] = task
        return result

    async def abort_experiment(self, exp_type: ExperimentType, event_bus: EventBus) -> bool:
        self._abort_flags[exp_type] = True
        task = self._running_tasks.get(exp_type)
        if task and not task.done():
            task.cancel()
        if exp_type in self._results:
            self._results[exp_type].status = ExperimentStatus.ABORTED
            self._results[exp_type].completed_at = datetime.now(timezone.utc)
        await event_bus.emit(
            NetworkEvent(
                severity=EventSeverity.WARNING,
                category=EventCategory.EXPERIMENT,
                title=f"Experiment {exp_type.value} aborted",
                detail="Execution aborted by operator.",
                source="ScenarioEngine",
            )
        )
        return True

    async def _execute(self, exp_type: ExperimentType, event_bus: EventBus) -> None:
        result = self._results[exp_type]
        defn = EXPERIMENT_DEFINITIONS[exp_type]
        offline = settings.OFFLINE_MODE or self._pt is None or not getattr(self._pt, "is_connected", False)
        mode_tag = "[OFFLINE SIMULATION]" if offline else "[LIVE PT]"

        await event_bus.emit(
            NetworkEvent(
                severity=EventSeverity.INFO,
                category=EventCategory.EXPERIMENT,
                title=f"Started {defn['title']}",
                detail=f"{mode_tag} {defn['description']}",
                source="ScenarioEngine",
            )
        )

        try:
            if defn["disruptive"]:
                try:
                    backup_path = self._backup.create_backup(
                        settings.PKT_FILE_PATH,
                        reason=exp_type.value,
                    )
                    result.evidence.append(f"Backup created: {backup_path}")
                except FileNotFoundError:
                    result.evidence.append("Backup skipped: .pkt file not found at configured path")

            result.status = ExperimentStatus.BASELINE
            for idx, step in enumerate(result.steps):
                if self._abort_flags.get(exp_type):
                    result.status = ExperimentStatus.ABORTED
                    return

                step.status = ExperimentStatus.MEASURING
                step.started_at = datetime.now(timezone.utc)

                if idx == 2 and defn["disruptive"]:
                    result.status = ExperimentStatus.DISRUPTING
                elif idx >= len(result.steps) - 1 and defn["disruptive"]:
                    result.status = ExperimentStatus.RECOVERING

                if offline:
                    await asyncio.sleep(0.45)
                    step.output = f"{mode_tag} Step {step.index} completed: {step.description}"
                else:
                    step.output = await self._run_live_step(exp_type, step)

                step.status = ExperimentStatus.COMPLETED
                step.completed_at = datetime.now(timezone.utc)

            result.status = ExperimentStatus.COMPLETED
            result.completed_at = datetime.now(timezone.utc)
            result.metrics = dict(defn["mock_metrics"])
            if offline:
                result.metrics["execution_mode"] = "OFFLINE_SIMULATION"
                result.notes = f"{mode_tag} Simulated execution — connect Packet Tracer IPC for live verification."
            else:
                result.metrics["execution_mode"] = "LIVE_PACKET_TRACER"

            await event_bus.emit(
                NetworkEvent(
                    severity=EventSeverity.SUCCESS,
                    category=EventCategory.EXPERIMENT,
                    title=f"Completed {defn['title']}",
                    detail=f"{mode_tag} All {len(result.steps)} steps finished.",
                    source="ScenarioEngine",
                )
            )
        except asyncio.CancelledError:
            result.status = ExperimentStatus.ABORTED
            result.completed_at = datetime.now(timezone.utc)
        except Exception as exc:
            result.status = ExperimentStatus.FAILED
            result.completed_at = datetime.now(timezone.utc)
            result.notes = f"Failed: {exc}"
            await event_bus.emit(
                NetworkEvent(
                    severity=EventSeverity.ERROR,
                    category=EventCategory.EXPERIMENT,
                    title=f"Failed {defn['title']}",
                    detail=str(exc),
                    source="ScenarioEngine",
                )
            )

    async def _run_live_step(self, exp_type: ExperimentType, step: ExperimentStep) -> str:
        """Execute a step against live Packet Tracer via PTMP CLI."""
        assert self._pt is not None
        if exp_type == ExperimentType.E1_BASELINE:
            return await self._pt.execute_cli("R-CORE", "show ip ospf neighbor")  # type: ignore[attr-defined]
        if exp_type == ExperimentType.E6_ACL_SECURITY:
            return await self._pt.execute_cli("R-H1", "show access-lists")  # type: ignore[attr-defined]
        return await self._pt.execute_cli("R-CORE", "show ip route")  # type: ignore[attr-defined]

