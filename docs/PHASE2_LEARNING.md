# Learning notes: training and evaluation

## What was built

The pipeline audits the selected Indian Telecom Kaggle file, trains a character TF-IDF/logistic-regression classifier, calibrates with a separate partition, compares random and template-aware splits, probes eight obfuscations, and records aggregate experiment results.

## Files to know

- `ml/data/audit.py`: label and dataset aggregate checks.
- `ml/preprocessing/templates.py`: approximate template keys.
- `ml/models/train.py`: split, vectorizer, classifier, calibration, artifact, metrics.
- `ml/evaluation/split_comparison.py`: leakage experiment and bootstrap intervals.
- `ml/robustness/transforms.py`: deterministic perturbations and conservative normalization.
- `ml/experiments/robustness.py`: attack/defense comparison.
- `ml/experiments/benchmarks.py`: calibration and CPU efficiency measurements.

## Decisions

The current selected corpus is Indian telecom SMS but uses only ham/spam labels. This does not mean every spam example is fraud, and the script audit found no Devanagari. Because romanized language is not labeled, Hinglish support remains unverified. Template groups mask URLs, phone-like numbers, and numeric strings; the grouping is approximate.

## Five viva questions

1. **Why keep calibration separate from training?** So predicted confidence can be adjusted without teaching the base classifier from calibration examples.
2. **What does template-aware splitting test?** Whether the classifier works on message structures absent from train and calibration.
3. **What is PR-AUC?** The area under the precision-recall curve; it summarizes the precision/recall tradeoff for the positive class.
4. **Why report attack recall?** It measures how many positive messages remain detected after controlled manipulations.
5. **Does this prove Hinglish accuracy?** No. The dataset lacks language annotations and the audit found no Devanagari script, so Hinglish performance needs its own labeled test set.
