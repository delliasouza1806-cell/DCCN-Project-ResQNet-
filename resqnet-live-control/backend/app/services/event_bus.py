"""In-process async event bus with SSE support."""

from __future__ import annotations

import asyncio
from typing import Optional

from app.models.events import NetworkEvent


class EventBus:
    """Singleton-ish event bus that keeps the last 1 000 events and fans out
    to SSE subscribers via asyncio queues."""

    _instance: Optional["EventBus"] = None

    def __new__(cls) -> "EventBus":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._events: list[NetworkEvent] = []
            cls._instance._subscribers: list[asyncio.Queue[NetworkEvent]] = []
            cls._instance._max_events = 1000
        return cls._instance

    # ── public API ───────────────────────────────────────────────────────

    @property
    def events(self) -> list[NetworkEvent]:
        return list(self._events)

    @property
    def subscribers(self) -> list[asyncio.Queue[NetworkEvent]]:
        return list(self._subscribers)

    async def emit(self, event: NetworkEvent) -> None:
        """Append *event* and push it to every subscriber queue."""
        self._events.append(event)
        # Trim to max
        if len(self._events) > self._max_events:
            self._events = self._events[-self._max_events :]

        dead_queues: list[asyncio.Queue[NetworkEvent]] = []
        for queue in self._subscribers:
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                dead_queues.append(queue)

        for q in dead_queues:
            self._subscribers.remove(q)

    def subscribe(self) -> asyncio.Queue[NetworkEvent]:
        """Create and return a new subscriber queue."""
        queue: asyncio.Queue[NetworkEvent] = asyncio.Queue(maxsize=256)
        self._subscribers.append(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[NetworkEvent]) -> None:
        """Remove a subscriber queue."""
        if queue in self._subscribers:
            self._subscribers.remove(queue)

    def get_recent(self, count: int = 50) -> list[NetworkEvent]:
        """Return the most recent *count* events (newest last)."""
        return list(self._events[-count:])
