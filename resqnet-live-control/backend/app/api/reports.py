"""Reporting and export API routes."""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone

from fastapi import APIRouter, Query
from fastapi.responses import Response

from app.api.serializers import _FRONTEND_EXP_KEY, serialize_experiment
from app.services.container import services

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/summary")
async def get_report_summary() -> dict:
    experiments = services.scenario_engine.list_experiments()
    completed = sum(1 for r in experiments.values() if r is not None and r.status.value == "COMPLETED")
    failed = sum(1 for r in experiments.values() if r is not None and r.status.value == "FAILED")
    return {
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "total_experiments": len(experiments),
        "completed": completed,
        "failed": failed,
        "uptime_seconds": services.uptime,
        "pt_connected": services.pt_provider.is_connected,
    }


@router.get("/export")
async def export_report(format: str = Query(default="json", pattern="^(json|csv)$")) -> Response:
    experiments = services.scenario_engine.list_experiments()
    rows = []
    for exp_type, fe_key in _FRONTEND_EXP_KEY.items():
        res = experiments.get(exp_type.value)
        if res is not None:
            rows.append(serialize_experiment(res))
        else:
            rows.append(
                {
                    "experiment_type": fe_key,
                    "status": "idle",
                    "success": False,
                    "summary": "Not executed yet",
                    "metrics": {},
                }
            )

    if format == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["experiment_type", "status", "success", "summary", "metrics"])
        for row in rows:
            writer.writerow(
                [
                    row["experiment_type"],
                    row["status"],
                    row["success"],
                    row["summary"],
                    json.dumps(row["metrics"]),
                ]
            )
        return Response(
            content=buf.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=resqnet_report.csv"},
        )

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "experiments": rows,
    }
    return Response(
        content=json.dumps(payload, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=resqnet_report.json"},
    )

