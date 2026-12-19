"""Compare stratified random evaluation with isolated template-group evaluation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline

from ml.models.calibration import fit_platt_calibrator
from ml.models.train import read_dataset
from ml.preprocessing.templates import normalize_template


def _model(seed: int) -> Pipeline:
    return Pipeline([("tfidf", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), min_df=2,
                                               max_features=200_000, sublinear_tf=True)),
                     ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=seed))])


def _metrics(y: np.ndarray, scores: np.ndarray, precision_floor: float = .9) -> dict[str, float | None]:
    predicted = (scores >= .5).astype(int)
    p, r, _thresholds = precision_recall_curve(y, scores)
    valid = np.flatnonzero(p[:-1] >= precision_floor)
    return {"precision": float(precision_score(y, predicted, zero_division=0)),
            "recall": float(recall_score(y, predicted, zero_division=0)),
            "f1": float(f1_score(y, predicted, zero_division=0)),
            "pr_auc": float(average_precision_score(y, scores)),
            "recall_at_precision_0_90": float(r[valid].max()) if len(valid) else None}


def _bootstrap(y: np.ndarray, scores: np.ndarray, seed: int, repeats: int = 500, groups: np.ndarray | None = None) -> dict[str, dict[str, float]]:
    rng = np.random.default_rng(seed)
    keys = ("precision", "recall", "f1", "pr_auc")
    samples = {k: [] for k in keys}
    group_rows = [np.flatnonzero(groups == group) for group in np.unique(groups)] if groups is not None else None
    for _ in range(repeats):
        if group_rows is None:
            ids = rng.integers(0, len(y), size=len(y))
        else:
            selected_groups = rng.integers(0, len(group_rows), size=len(group_rows))
            ids = np.concatenate([group_rows[i] for i in selected_groups])
        if len(np.unique(y[ids])) < 2:
            continue
        values = _metrics(y[ids], scores[ids])
        for key in keys:
            samples[key].append(values[key])
    return {k: {"low_95": float(np.quantile(v, .025)), "high_95": float(np.quantile(v, .975))}
            for k, v in samples.items() if v}


def _fit_split(texts, labels, train_idx, cal_idx, test_idx, seed, bootstrap_repeats, test_groups=None):
    y = np.asarray(labels)
    if len(np.unique(y[train_idx])) < 2 or len(np.unique(y[cal_idx])) < 2 or len(np.unique(y[test_idx])) < 2:
        raise ValueError("Each train, calibration, and test partition must contain both classes; dataset has too few independent templates.")
    base = _model(seed)
    base.fit([texts[i] for i in train_idx], y[train_idx])
    calibrated = fit_platt_calibrator(base, [texts[i] for i in cal_idx], y[cal_idx])
    test_y = y[test_idx]
    scores = calibrated.predict_proba([texts[i] for i in test_idx])[:, 1]
    return {"n_test": len(test_idx), "metrics": _metrics(test_y, scores),
            "bootstrap_95": _bootstrap(test_y, scores, seed, bootstrap_repeats, test_groups),
            "bootstrap_unit": "template_groups" if test_groups is not None else "messages"}


def compare(dataset: Path, seed: int = 42, bootstrap_repeats: int = 500) -> dict:
    texts, labels = read_dataset(dataset)
    y = np.asarray(labels)
    idx = np.arange(len(texts))
    train_cal, test_idx = train_test_split(idx, test_size=.3, random_state=seed, stratify=y)
    train_idx, cal_idx = train_test_split(train_cal, test_size=1 / 7, random_state=seed, stratify=y[train_cal])
    random_result = _fit_split(texts, y, train_idx, cal_idx, test_idx, seed, bootstrap_repeats)
    groups = np.asarray([normalize_template(t) for t in texts])
    first = GroupShuffleSplit(n_splits=1, test_size=.3, random_state=seed)
    train_cal_pos, test_pos = next(first.split(idx, y, groups))
    second = GroupShuffleSplit(n_splits=1, test_size=1 / 7, random_state=seed + 1)
    train_pos, cal_pos = next(second.split(train_cal_pos, y[train_cal_pos], groups[train_cal_pos]))
    train_group, cal_group = train_cal_pos[train_pos], train_cal_pos[cal_pos]
    group_result = _fit_split(texts, y, train_group, cal_group, test_pos, seed, bootstrap_repeats, groups[test_pos])
    sets = [set(groups[part]) for part in (train_group, cal_group, test_pos)]
    if any(sets[i] & sets[j] for i in range(3) for j in range(i + 1, 3)):
        raise AssertionError("template group leakage detected")
    report = {"seed": seed, "source_file": dataset.name, "source_rows": len(texts),
              "random_split": {**random_result, "split_sizes": {"train": len(train_idx), "calibration": len(cal_idx), "test": len(test_idx)}},
              "template_group_split": {**group_result, "split_sizes": {"train": len(train_group), "calibration": len(cal_group), "test": len(test_pos)},
                                       "unique_template_groups": len(np.unique(groups))},
              "split_inflation_f1": random_result["metrics"]["f1"] - group_result["metrics"]["f1"],
              "note": "A positive difference indicates random split F1 was higher on this run; it does not prove universal inflation."}
    from backend.app.database import record_experiment

    record_experiment("split_comparison", "char_tfidf_logreg", seed,
                      {"dataset": dataset.name, "bootstrap_repeats": bootstrap_repeats},
                      {"random_f1": random_result["metrics"]["f1"], "group_f1": group_result["metrics"]["f1"]})
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--bootstrap-repeats", type=int, default=500)
    parser.add_argument("--output", type=Path, default=Path("artifacts/results/split_comparison.json"))
    args = parser.parse_args()
    report = compare(args.dataset, args.seed, args.bootstrap_repeats)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
