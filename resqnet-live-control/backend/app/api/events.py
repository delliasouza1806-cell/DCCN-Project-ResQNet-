"""Event log and Server-Sent Events (SSE) stream API routes."""

from __future__ import annotations

import asyncio
import json

from fastapi import APIRouter, Query
from sse_starlette.sse import EventSourceResponse

from app.api.serializers import serialize_event
from app.services.container import services

router = APIRouter(prefix="/events", tags=["events"])


@router.get("")
async def get_events(count: int = Query(default=50, ge=1, le=1000)) -> list[dict]:
    events = services.event_bus.get_recent(count)
    return [serialize_event(ev) for ev in events]


@router.get("/stream")
async def stream_events() -> EventSourceResponse:
    async def event_generator():
        queue = services.event_bus.subscribe()
        try:
            while True:
                try:
                    ev = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield {
                        "event": "message",
                        "data": json.dumps(serialize_event(ev)),
                    }
                except asyncio.TimeoutError:
                    yield {"event": "ping", "data": "{}"}
        finally:
            services.event_bus.unsubscribe(queue)

    return EventSourceResponse(event_generator())

