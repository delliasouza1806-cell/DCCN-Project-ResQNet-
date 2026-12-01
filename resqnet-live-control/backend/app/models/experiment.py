"""Models for the experiment / scenario subsystem."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ExperimentType(str, Enum):
    E1_BASELINE = "E1_BASELINE"
    E2_H1_LINK_FAILURE = "E2_H1_LINK_FAILURE"
    E3_H3_LINK_FAILURE = "E3_H3_LINK_FAILURE"
    E4_DUAL_FAILURE = "E4_DUAL_FAILURE"
    E5_OSPF_CONVERGENCE = "E5_OSPF_CONVERGENCE"
    E6_ACL_SECURITY = "E6_ACL_SECURITY"
    E7_STATIC_ROUTING = "E7_STATIC_ROUTING"


class ExperimentStatus(str, Enum):
    IDLE = "IDLE"
    PREPARING = "PREPARING"
    BASELINE = "BASELINE"
    DISRUPTING = "DISRUPTING"
    MEASURING = "MEASURING"
    RECOVERING = "RECOVERING"
    VERIFYING = "VERIFYING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ABORTED = "ABORTED"


class ExperimentStep(BaseModel):
    index: int
    description: str
    status: ExperimentStatus = ExperimentStatus.IDLE
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    output: Optional[str] = None
    error: Optional[str] = None


class ExperimentResult(BaseModel):
    experiment_type: ExperimentType
    status: ExperimentStatus = ExperimentStatus.IDLE
    steps: list[ExperimentStep] = Field(default_factory=list)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    evidence: list[str] = Field(default_factory=list)
    metrics: dict[str, object] = Field(default_factory=dict)
    notes: str = ""


class PingResult(BaseModel):
    source: str
    destination: str
    sent: int = 0
    received: int = 0
    lost: int = 0
    min_rtt: float = 0.0
    avg_rtt: float = 0.0
    max_rtt: float = 0.0
    success: bool = False


class DiagnosticResult(BaseModel):
    test_type: str
    target: str
    success: bool = False
    output: str = ""
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
