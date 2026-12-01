"""API FastAPI do SIMOO."""
from __future__ import annotations

import os
from typing import Any

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

from . import __version__, export
from .analysis import compare, monte_carlo, what_if
from .analyst import analyze
from .engine import normalize, simulate
from .graph import run_pipeline
from .store import Store
from .templates import TEMPLATES

app = FastAPI(title="SIMOO API", version=__version__, description="Simulate. Predict. Decide.")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","), allow_methods=["*"], allow_headers=["*"])
store = Store()


class RunRequest(BaseModel):
    scenario: dict[str, Any]
    runs: int = Field(1000, ge=1, le=200_000)
    seed: int = 42


class WhatIfRequest(RunRequest):
    overrides: dict[str, Any]


class CompareRequest(BaseModel):
    options: list[dict[str, Any]] = Field(min_length=2)
    runs: int = Field(500, ge=1, le=50_000)
    seed: int = 42


def _guard(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except (ValueError, KeyError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "version": __version__}


@app.get("/api/templates")
def templates() -> list[dict[str, Any]]:
    return TEMPLATES


@app.post("/api/simulate")
def single(req: RunRequest) -> dict[str, Any]:
    """Uma execução com log completo de eventos (Timeline)."""
    return _guard(lambda: simulate(normalize(req.scenario), req.seed, record=True))


@app.post("/api/montecarlo")
def mc(req: RunRequest) -> dict[str, Any]:
    return _guard(monte_carlo, req.scenario, req.runs, req.seed)


@app.post("/api/whatif")
def whatif(req: WhatIfRequest) -> dict[str, Any]:
    return _guard(what_if, req.scenario, req.overrides, req.runs, req.seed)


@app.post("/api/compare")
def comparison(req: CompareRequest) -> dict[str, Any]:
    return _guard(compare, req.options, req.runs, req.seed)


@app.post("/api/analyze")
def full(req: RunRequest) -> dict[str, Any]:
    """Pipeline completo: Monte Carlo + Risk Intelligence + AI Analyst."""
    state = _guard(run_pipeline, req.scenario, req.runs, req.seed)
    rid = store.put("report", {"monte_carlo": state["monte_carlo"], "analysis": state["analysis"]})
    return {"report_id": rid, "monte_carlo": state["monte_carlo"], "analysis": state["analysis"]}


def _job(job_id: str, req: RunRequest) -> None:
    try:
        state = run_pipeline(req.scenario, req.runs, req.seed)
        store.put("job", {"status": "done", "report": {"monte_carlo": state["monte_carlo"], "analysis": state["analysis"]}}, job_id)
    except Exception as exc:  # noqa: BLE001
        store.put("job", {"status": "failed", "error": str(exc)}, job_id)


@app.post("/api/jobs", status_code=202)
def enqueue(req: RunRequest, bg: BackgroundTasks) -> dict[str, str]:
    """Simulações grandes rodam em segundo plano; consulte com GET /api/jobs/{id}."""
    job_id = store.put("job", {"status": "running"})
    bg.add_task(_job, job_id, req)
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
def job(job_id: str) -> dict[str, Any]:
    data = store.get("job", job_id)
    if not data:
        raise HTTPException(404, "job não encontrado")
    return data


@app.get("/api/export/{report_id}.{fmt}")
def export_report(report_id: str, fmt: str) -> Response:
    report = store.get("report", report_id)
    if not report:
        raise HTTPException(404, "relatório não encontrado")
    if fmt == "json":
        return Response(export.to_json(report), media_type="application/json")
    if fmt == "csv":
        return Response(export.to_csv(report), media_type="text/csv")
    if fmt == "pdf":
        return Response(export.to_pdf(report), media_type="application/pdf")
    raise HTTPException(400, "formato deve ser json, csv ou pdf")
