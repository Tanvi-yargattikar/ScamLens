"""FastAPI entry point for ScamLens."""

from __future__ import annotations

import json
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.app.database import init_db, recent_experiments
from backend.app.services.analyzer import analyze
from backend.app.services.insights import inspect_links, save_feedback, word_impact
from ml.robustness.transforms import normalize_defense, transform

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("scamlens.api")


@asynccontextmanager
async def lifespan(_app):
    init_db()
    yield


app = FastAPI(title="ScamLens API", version="2.0.0", description="Message analysis and robustness research API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","), allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["*"])


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    model: Literal["fast", "smart"] = "fast"
    defense: bool = False


class LabRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    transformations: list[Literal["leetspeak", "zero_width", "homoglyphs", "spacing", "mixed_script", "hxxp", "emoji_stuffing", "alternating_case"]] = Field(min_length=1, max_length=8)
    intensity: float = Field(default=.3, ge=.1, le=.5)
    seed: int = Field(default=42, ge=0, le=2**31 - 1)
    model: Literal["fast", "smart"] = "fast"


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    # Never log request bodies: they may contain sensitive communications.
    logger.exception("Unhandled request error: %s", type(exc).__name__)
    return JSONResponse(status_code=500, content={"detail": "Internal analysis error"})


@app.get("/api/health")
def health():
    model_ready = Path("artifacts/models/scamlens_char_model.joblib").is_file()
    return {"status": "ok", "model_ready": model_ready}


@app.get("/api/version")
def version():
    return {"name": "ScamLens", "version": app.version, "model": "char_tfidf_logreg"}


@app.post("/api/analyze")
def analyze_message(payload: AnalyzeRequest):
    if payload.model == "smart":
        raise HTTPException(status_code=503, detail="Smart model has not been trained in this build.")
    try:
        return analyze(payload.text, payload.defense)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/lab")
def run_lab(payload: LabRequest):
    if payload.model == "smart":
        raise HTTPException(status_code=503, detail="Smart model has not been trained in this build.")
    try:
        original = analyze(payload.text)
        attacked = payload.text
        applied = []
        for i, name in enumerate(payload.transformations):
            attacked, metadata = transform(attacked, name, payload.intensity, payload.seed + i)
            applied.append(metadata)
        attacked_result = analyze(attacked)
        defended_text = normalize_defense(attacked)
        defended_result = analyze(defended_text)
        defended_result["defense_applied"] = True
        defended_result["normalized_text"] = defended_text
        return {"original": original, "attacked_message": attacked, "applied_transformations": applied,
                "attacked": attacked_result, "defended": defended_result,
                "score_delta": round(float(attacked_result["risk"]) - float(original["risk"]), 4)}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def _metrics():
    path = Path("artifacts/models/metrics.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


@app.get("/api/results/summary")
def results():
    report = _metrics()
    return {"available": report is not None, "training_report": report, "experiments": recent_experiments()}


def _experiment_file(name: str):
    path = Path("artifacts/results") / f"{name}.json"
    if not path.is_file():
        return {"available": False, "result": None}
    return {"available": True, "result": json.loads(path.read_text(encoding="utf-8"))}


@app.get("/api/results/split-inflation")
def split_inflation():
    return _experiment_file("split_comparison")


@app.get("/api/results/robustness")
def robustness_results():
    return _experiment_file("robustness")


@app.get("/api/results/defense")
def defense_results():
    robustness = _experiment_file("robustness")
    if not robustness["available"]:
        return {"available": False, "result": None}
    result = robustness["result"]
    return {"available": True, "result": {"clean_control_metrics": result["clean_control_metrics"],
                                           "clean_label_flip_rate_vs_baseline": result["clean_label_flip_rate_vs_baseline"],
                                           "mean_attacked_recall": result["mean_attacked_recall"]}}


@app.get("/api/results/calibration")
def calibration_results():
    return _experiment_file("calibration")


@app.get("/api/results/efficiency")
def efficiency_results():
    return _experiment_file("efficiency")


class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


class FeedbackRequest(BaseModel):
    correct_label: Literal["scam", "genuine"]
    note: str = Field(default="", max_length=300)


@app.post("/api/explain")
def explain(payload: TextRequest):
    return {"words": word_impact(payload.text), "links": inspect_links(payload.text)}


@app.post("/api/feedback")
def feedback(payload: FeedbackRequest):
    save_feedback(payload.correct_label, payload.note)
    return {"saved": True}


_frontend_dist = Path("frontend/dist")
if _frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=str(_frontend_dist), html=True), name="frontend")
