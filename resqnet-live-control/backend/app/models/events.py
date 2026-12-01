"""Event models for the real-time event bus."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class EventSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
    SUCCESS = "SUCCESS"


class EventCategory(str, Enum):
    CONNECTION = "CONNECTION"
    DEVICE = "DEVICE"
    LINK = "LINK"
    OSPF = "OSPF"
    EXPERIMENT = "EXPERIMENT"
    DIAGNOSTIC = "DIAGNOSTIC"
    SYSTEM = "SYSTEM"


class NetworkEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    severity: EventSeverity = EventSeverity.INFO
    category: EventCategory = EventCategory.SYSTEM
    title: str = ""
    detail: str = ""
    source: Optional[str] = None
