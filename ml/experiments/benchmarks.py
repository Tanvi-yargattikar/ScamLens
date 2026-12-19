"""Measure calibration reliability and CPU inference efficiency on held-out data."""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import time
from itertools import pairwise
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import brier_score_loss
from sklearn.model_selection import train_test_split

from ml.models.train import read_dataset


def run(dataset: Path, model_path: Path = Path("artifacts/models/scamlens_char_model.joblib"), seed: int = 42, runs: int = 300) -> tuple[dict, dict]:
    texts, labels = read_dataset(dataset)
    y = np.asarray(labels)
    indices = np.arange(len(texts))
    _, test_idx = train_test_split(indices, test_size=.3, random_state=seed, stratify=y)
    artifact = joblib.load(model_path)
    model = artifact["calibrated"] if isinstance(artifact, dict) else artifact
    test_texts = [texts[i] for i in test_idx]
    test_y = y[test_idx]
    scores = model.predict_proba(test_texts)[:, 1]
    bins = []
    edges = np.linspace(0, 1, 11)
    for low, high in pairwise(edges):
        mask = (scores >= low) & ((scores < high) if high < 1 else (scores <= high))
        if mask.any():
            bins.append({"lower": float(low), "upper": float(high), "count": int(mask.sum()),
                         "mean_confidence": float(scores[mask].mean()), "fraction_positive": float(test_y[mask].mean())})
    ece = float(sum(item["count"] / len(test_y) * abs(item["mean_confidence"] - item["fraction_positive"]) for item in bins))
    calibration = {"seed": seed, "source_file": dataset.name, "test_size": len(test_idx),
                   "brier_score": float(brier_score_loss(test_y, scores)), "expected_calibration_error": ece,
                   "reliability_bins": bins, "note": "Bins and calibration errors are measured on the held-out random split; template duplicates may cross splits."}

    sample_texts = [test_texts[i % len(test_texts)] for i in range(min(50, max(1, len(test_texts))))]
    for text in sample_texts[:10]:
        model.predict_proba([text])
    latencies = []
    for i in range(runs):
        text = sample_texts[i % len(sample_texts)]
        started = time.perf_counter_ns()
        model.predict_proba([text])
        latencies.append((time.perf_counter_ns() - started) / 1_000_000)
    model_size = model_path.stat().st_size
    efficiency = {"seed": seed, "source_file": dataset.name, "hardware": platform.platform(),
                  "processor": platform.processor() or platform.machine(), "inference_runs": runs,
                  "model_size_bytes": model_size, "model_size_mb": model_size / (1024 * 1024),
                  "median_latency_ms": statistics.median(latencies),
                  "p50_latency_ms": float(np.percentile(latencies, 50)),
                  "p95_latency_ms": float(np.percentile(latencies, 95)),
                  "note": "CPU, single-message inference. Latency depends on this machine and software environment."}
    return calibration, efficiency


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--model", type=Path, default=Path("artifacts/models/scamlens_char_model.joblib"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--runs", type=int, default=300)
    args = parser.parse_args()
    calibration, efficiency = run(args.dataset, args.model, args.seed, args.runs)
    output = Path("artifacts/results")
    output.mkdir(parents=True, exist_ok=True)
    (output / "calibration.json").write_text(json.dumps(calibration, indent=2), encoding="utf-8")
    (output / "efficiency.json").write_text(json.dumps(efficiency, indent=2), encoding="utf-8")
    from backend.app.database import record_experiment

    record_experiment("calibration", "char_tfidf_logreg", args.seed, {"test_size": calibration["test_size"]},
                      {"brier_score": calibration["brier_score"], "ece": calibration["expected_calibration_error"]})
    record_experiment("efficiency", "char_tfidf_logreg", args.seed, {"inference_runs": args.runs},
                      {"model_size_bytes": efficiency["model_size_bytes"], "p50_ms": efficiency["p50_latency_ms"], "p95_ms": efficiency["p95_latency_ms"]})
    print(json.dumps({"calibration": calibration, "efficiency": efficiency}, indent=2))


if __name__ == "__main__":
    main()
