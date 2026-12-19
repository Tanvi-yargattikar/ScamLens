"""Train a character TF-IDF logistic regression model from Kaggle/UCI SMS data."""

from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from ml.data.audit import LABEL_MAP
from ml.models.calibration import fit_platt_calibrator


def read_dataset(path: Path) -> tuple[list[str], list[int]]:
    """Read Kaggle spam.csv (v1/v2) or label-first TSV; reject unknown schemas."""
    texts: list[str] = []
    labels: list[int] = []
    rows = []
    if path.suffix.casefold() == ".csv":
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            # Kaggle exports are RFC-style CSV; Sniffer can infer doublequote=False
            # from message punctuation and silently split valid quoted messages.
            rows = list(csv.DictReader(f, delimiter=",", quotechar='"', doublequote=True))
    if rows:
        columns = {str(k).strip().casefold() for k in rows[0] if k}
    else:
        columns = set()
    if rows and {"v1", "v2"}.issubset(columns):
        label_col, text_col = "v1", "v2"
    elif rows and any(label in columns for label in ("label", "category", "class")) and any(text in columns for text in ("msg", "message", "text", "sms")):
        label_col = next(k for k in ("label", "category", "class") if k in columns)
        text_col = next(k for k in ("msg", "message", "text", "sms") if k in columns)
    else:
        label_col = text_col = None
    if rows and label_col and text_col:
        # Canonical Kaggle CSV; extra columns are ignored.
        for row in rows:
            clean = {str(k).strip().casefold(): v for k, v in row.items() if k}
            label = str(clean.get(label_col, "")).strip().casefold()
            text = str(clean.get(text_col, "")).strip()
            if label in LABEL_MAP and text:
                texts.append(text)
                labels.append(LABEL_MAP[label])
    else:
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            for row in csv.reader(f, delimiter="\t"):
                if len(row) >= 2 and row[0].strip().casefold() in LABEL_MAP:
                    texts.append("\t".join(row[1:]).strip())
                    labels.append(LABEL_MAP[row[0].strip().casefold()])
    if len(texts) < 20 or len(set(labels)) != 2:
        raise ValueError(f"Expected at least 20 labeled rows from ham/spam dataset; found {len(texts)}.")
    return texts, labels


def train(input_path: Path, output_dir: Path, seed: int = 42) -> dict[str, object]:
    """Fit on train data, calibrate on isolated calibration data, report test metrics."""
    random.seed(seed)
    np.random.seed(seed)
    texts, labels = read_dataset(input_path)
    idx = np.arange(len(texts))
    train_cal, test_idx = train_test_split(idx, test_size=.3, random_state=seed, stratify=labels)
    train_idx, cal_idx = train_test_split(train_cal, test_size=1 / 7, random_state=seed, stratify=np.array(labels)[train_cal])
    model = Pipeline([
        ("tfidf", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), min_df=2, max_features=200_000, sublinear_tf=True)),
        ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=seed)),
    ])
    model.fit([texts[i] for i in train_idx], np.array(labels)[train_idx])
    calibrated = fit_platt_calibrator(model, [texts[i] for i in cal_idx], np.array(labels)[cal_idx])
    y = np.array(labels)[test_idx]
    scores = calibrated.predict_proba([texts[i] for i in test_idx])[:, 1]
    pred = (scores >= .5).astype(int)
    report: dict[str, object] = {
        "created_at": datetime.now(timezone.utc).isoformat(),  # noqa: UP017
        "source_file": input_path.name,
        "source_rows": len(texts),
        "split_sizes": {"train": len(train_idx), "calibration": len(cal_idx), "test": len(test_idx)},
        "seed": seed,
        "model": "Character TF-IDF (2-5) + Logistic Regression + Platt calibration",
        "split_note": "Stratified random split. Template-group leakage evaluation is a separate research experiment.",
        "metrics": {
            "precision": float(precision_score(y, pred, zero_division=0)),
            "recall": float(recall_score(y, pred, zero_division=0)),
            "f1": float(f1_score(y, pred, zero_division=0)),
            "pr_auc": float(average_precision_score(y, scores)),
            "brier": float(brier_score_loss(y, scores)),
        },
        "classification_report": classification_report(y, pred, target_names=["legitimate", "spam_or_scam"], output_dict=True, zero_division=0),
        "notice": "Indian telecom SMS ham/spam labels may include promotions rather than fraud. The audit found no Devanagari text; Hinglish coverage is not verified. This is a random split and repeated templates may inflate scores.",
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump({"calibrated": calibrated, "base": model}, output_dir / "scamlens_char_model.joblib", compress=3)
    (output_dir / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    from backend.app.database import record_experiment

    record_experiment("training", "char_tfidf_logreg", seed,
                      {"source_file": input_path.name, "source_rows": len(texts), "split_sizes": report["split_sizes"]},
                      report["metrics"])
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/models"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(json.dumps(train(args.dataset, args.output_dir, args.seed), indent=2))


if __name__ == "__main__":
    main()
