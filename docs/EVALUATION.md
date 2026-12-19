# Executed evaluation record

Dataset: Kaggle Indian Telecom SMS Spam Collection, local audited copy. Seed: 42. Model: char TF-IDF (2–5 grams) + class-weighted logistic regression, sigmoid calibration. Training used 60%/10%/30% train/calibration/test partitions; the random split was stratified. These are results for this dataset and run only. The Kaggle repository describes spam/ham labels, not scam ground truth, and the audit found no Devanagari script.

## Random split and template-group split

Executed by `python -m ml.evaluation.split_comparison data/raw/spam_ham_india.csv --seed 42 --bootstrap-repeats 300`.

| Metric | Random | Template-aware |
|---|---:|---:|
| Test rows | 681 | 636 |
| Precision | 1.0000 (95% CI 1.0000–1.0000) | 1.0000 (95% CI 1.0000–1.0000) |
| Recall | 0.9911 (95% CI 0.9771–1.0000) | 0.9748 (95% CI 0.9556–0.9919) |
| F1 | 0.9955 (95% CI 0.9884–1.0000) | 0.9872 (95% CI 0.9773–0.9959) |
| PR-AUC | 1.0000 (95% CI 1.0000–1.0000) | 0.9998 (95% CI 0.9993–1.0000) |
| Recall at precision ≥ 0.90 | 1.0000 | 1.0000 |

Random-split F1 exceeded template-aware F1 by 0.00828 (0.83 percentage points) on this seed. This is a measured difference for one run, not proof that random splitting always inflates performance. The comparison report verifies no normalized template group crosses train, calibration, and test partitions. Random split intervals resample test messages; template-aware intervals resample test template groups. The exact metrics JSON is `artifacts/results/split_comparison.json`.

## Robustness and defenses

Executed all eight attack families at intensities 0.1, 0.3, and 0.5 on 224 held-out spam messages. The four evaluated configurations were baseline, baseline + normalization, perturbation-augmented training, and augmentation + normalization. Clean controls retained F1 0.9955 for all four; augmentation changed 0.29% of clean baseline labels relative to baseline. Mean recall across 24 attacked test sets:

| Configuration | Mean attacked recall |
|---|---:|
| Baseline | 0.9833 |
| Baseline + normalization | 0.9905 |
| Perturbation augmentation | 0.9924 |
| Augmentation + normalization | 0.9914 |

These attack tests are controlled transformations of this corpus; they do not estimate real-world fraud prevalence or generalize automatically to unseen message sources. Full per-technique results are in `artifacts/results/robustness.json`.

## Calibration

Held-out random split: Brier score 0.00346; expected calibration error 0.01938 using equal-width bins. See `artifacts/results/calibration.json`. These calibration measures inherit the split's template overlap limitation.

## Efficiency

On the recorded Windows CPU run: model artifact 0.482 MB; 200 single-message inference runs had median/p50 2.87 ms and p95 4.56 ms. Hardware details and raw timing data are in `artifacts/results/efficiency.json`. Latency depends on hardware and environment.

## Reproducibility

The actual metric and experiment configuration files are stored in `artifacts/results/`, and SQLite stores aggregate experiment records only. Raw text is not written into the report or database. Re-run training and experiments after changing the dataset or seed; do not combine results from different splits without documenting it.
