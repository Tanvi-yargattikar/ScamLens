"""Measure seeded attacks and normalization/augmentation defenses on held-out data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

from ml.evaluation.split_comparison import _model
from ml.models.calibration import fit_platt_calibrator
from ml.models.train import read_dataset
from ml.robustness.transforms import normalize_defense, transform

TECHNIQUES = ("leetspeak", "zero_width", "homoglyphs", "spacing", "mixed_script", "hxxp", "emoji_stuffing", "alternating_case")
INTENSITIES = (.1, .3, .5)


def _measure(y, scores):
    pred = (scores >= .5).astype(int)
    return {"precision": float(precision_score(y, pred, zero_division=0)),
            "recall": float(recall_score(y, pred, zero_division=0)),
            "f1": float(f1_score(y, pred, zero_division=0))}


def run(dataset: Path, model_path: Path = Path("artifacts/models/scamlens_char_model.joblib"), seed: int = 42) -> dict:
    texts, labels = read_dataset(dataset)
    y = np.asarray(labels)
    indices = np.arange(len(texts))
    train_cal, test_idx = train_test_split(indices, test_size=.3, random_state=seed, stratify=y)
    train_idx, cal_idx = train_test_split(train_cal, test_size=1 / 7, random_state=seed, stratify=y[train_cal])
    saved = joblib.load(model_path)
    if not isinstance(saved, dict) or "calibrated" not in saved:
        raise ValueError("Model artifact format is not supported; retrain with the current training script.")
    baseline = saved["calibrated"]
    augmented_base = _model(seed)
    augmented_texts = [texts[i] for i in train_idx]
    augmented_labels = list(y[train_idx])
    scam_train = [i for i in train_idx if y[i] == 1]
    for position, idx in enumerate(scam_train):
        variant, _ = transform(texts[idx], TECHNIQUES[position % len(TECHNIQUES)], .3, seed + position)
        if variant != texts[idx]:
            augmented_texts.append(variant)
            augmented_labels.append(1)
    augmented_base.fit(augmented_texts, augmented_labels)
    augmented = fit_platt_calibrator(augmented_base, [texts[i] for i in cal_idx], y[cal_idx])

    test_texts = [texts[i] for i in test_idx]
    test_y = y[test_idx]
    scam_positions = [i for i, val in enumerate(test_y) if val == 1]
    clean_scores = {
        "A_baseline": baseline.predict_proba(test_texts)[:, 1],
        "B_normalized": baseline.predict_proba([normalize_defense(t) for t in test_texts])[:, 1],
        "C_augmented": augmented.predict_proba(test_texts)[:, 1],
        "D_augmented_normalized": augmented.predict_proba([normalize_defense(t) for t in test_texts])[:, 1],
    }
    clean_metrics = {name: _measure(test_y, scores) for name, scores in clean_scores.items()}
    clean_flip_rates = {name: float(np.mean((scores >= .5) != (clean_scores["A_baseline"] >= .5))) for name, scores in clean_scores.items()}
    results = []
    for technique in TECHNIQUES:
        for intensity in INTENSITIES:
            mixed_texts = list(test_texts)
            for pos, global_idx in zip(scam_positions, [test_idx[p] for p in scam_positions]):
                mixed_texts[pos], _ = transform(texts[global_idx], technique, intensity, seed + int(global_idx))
            defended_texts = [normalize_defense(t) for t in mixed_texts]
            scores = {
                "A_baseline": baseline.predict_proba(mixed_texts)[:, 1],
                "B_normalized": baseline.predict_proba(defended_texts)[:, 1],
                "C_augmented": augmented.predict_proba(mixed_texts)[:, 1],
                "D_augmented_normalized": augmented.predict_proba(defended_texts)[:, 1],
            }
            results.append({"technique": technique, "intensity": intensity,
                            "configurations": {name: _measure(test_y, value) for name, value in scores.items()}})
    mean_attack_recall = {name: float(np.mean([r["configurations"][name]["recall"] for r in results])) for name in clean_metrics}
    report = {"seed": seed, "source_file": dataset.name, "source_rows": len(texts),
              "test_size": len(test_idx), "tested_scam_messages": len(scam_positions),
              "clean_control_metrics": clean_metrics, "clean_label_flip_rate_vs_baseline": clean_flip_rates,
              "mean_attacked_recall": mean_attack_recall, "runs": results,
              "note": "Augmentation adds one deterministic transformed training variant for each scam training message when the transform changes the text. Metrics describe this dataset/split only."}
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--model", type=Path, default=Path("artifacts/models/scamlens_char_model.joblib"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("artifacts/results/robustness.json"))
    args = parser.parse_args()
    report = run(args.dataset, args.model, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    from backend.app.database import record_experiment

    record_experiment("robustness", "char_tfidf_logreg", args.seed,
                      {"source_file": args.dataset.name, "test_size": report["test_size"], "runs": len(report["runs"])},
                      {"clean_control_metrics": report["clean_control_metrics"], "mean_attacked_recall": report["mean_attacked_recall"]})
    print(json.dumps({k: v for k, v in report.items() if k != "runs"}, indent=2))


if __name__ == "__main__":
    main()
