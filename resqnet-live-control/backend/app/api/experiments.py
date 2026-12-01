"""Experiment execution and status API routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.api.serializers import (
    _FRONTEND_EXP_KEY,
    resolve_experiment_type,
    serialize_experiment,
)
from app.services.container import services

router = APIRouter(prefix="/experiments", tags=["experiments"])


class StartExperimentRequest(BaseModel):
    confirmation: bool = False


@router.get("")
async def list_experiments() -> dict[str, dict | None]:
    raw = services.scenario_engine.list_experiments()
    out: dict[str, dict | None] = {}
    for exp_type, fe_key in _FRONTEND_EXP_KEY.items():
        res = raw.get(exp_type.value)
        out[fe_key] = serialize_experiment(res) if res else None
    return out


@router.post("/{exp_type}/start")
async def start_experiment(exp_type: str, req: StartExperimentRequest) -> dict:
    try:
        resolved = resolve_experiment_type(exp_type)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown experiment: {exp_type}") from exc

    try:
        res = await services.scenario_engine.start_experiment(
            resolved,
            event_bus=services.event_bus,
            confirmed=req.confirmation,
        )
        return serialize_experiment(res)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/{exp_type}/abort")
async def abort_experiment(exp_type: str) -> dict:
    try:
        resolved = resolve_experiment_type(exp_type)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown experiment: {exp_type}") from exc

    await services.scenario_engine.abort_experiment(resolved, services.event_bus)
    return {"message": f"Experiment {exp_type} aborted."}


@router.get("/{exp_type}/status")
async def get_experiment_status(exp_type: str) -> dict:
    try:
        resolved = resolve_experiment_type(exp_type)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown experiment: {exp_type}") from exc
    return serialize_experiment(services.scenario_engine.get_status(resolved))


@router.get("/{exp_type}/results")
async def get_experiment_results(exp_type: str) -> dict:
    return await get_experiment_status(exp_type)

